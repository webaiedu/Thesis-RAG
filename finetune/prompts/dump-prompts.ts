/**
 * Fine-tuning data, step 1: the exact prompts the app would send for each training question.
 *
 * Runs the real ChatService (backend/src/chat, unchanged, baseline-v1 prompt) with a stand-in
 * LLM that only records what it is given: system prompt, history, max_tokens, temperature.
 * Nothing calls LM Studio. The retrieval server must be running (search + case search).
 *
 * Routing mimics Auto mode without calling the router model:
 *   - statute question, routable domain  -> {type: law, domains: [gold domain]}
 *   - question about a court decision    -> {type: law, domains: [best-matching routable domain]}
 *                                           (cases are hidden from the router; ChatService adds them)
 *   - gold domain = fallback (uncategorized, hidden from the router) -> {type: unsupported}
 *                                           (ChatService searches the fallback, as in the app)
 * Each question gets one of the 9 answer settings (effort x technicality), spread evenly by a
 * hash of its id, so the model learns every setting. --all-settings gives all 9 per question.
 *
 *   finetune/prompts/run.sh --in eval/data/train.jsonl --out finetune/work/prompts-train.jsonl \
 *        [--limit N] [--workers 4] [--all-settings]
 *   Check mode: --route-cache eval/runs/route-cache.jsonl --all-settings on eval/data/test.jsonl
 *   reuses the benchmark's router decisions; finetune/check_prompts.py then compares the sources
 *   with the stored B0 answers (they must be identical).
 *
 * Resumable: keys already in --out are skipped.
 */
import * as dotenv from 'dotenv';
import * as fs from 'fs';
import * as path from 'path';
import { createHash } from 'crypto';

// run.sh starts this from the repo root, so backend/.env is found relative to the cwd.
dotenv.config({ path: path.resolve(process.cwd(), 'backend/.env') });

import { Logger } from '@nestjs/common';
import { ChatService } from '../../backend/src/chat/chat.service';
import { RetrievalService } from '../../backend/src/chat/retrieval.service';
import { Decision, casesDomainId, fallbackDomainId } from '../../backend/src/chat/router.service';
import { EFFORTS, TECHNICALITIES, AnswerSettings } from '../../backend/src/chat/answer.config';
import { MessageDto } from '../../backend/src/chat/chat.dto';
import { Domain } from '../../backend/src/chat/chat.types';

type Effort = AnswerSettings['effort'];
type Tech = AnswerSettings['technicality'];
const SETTINGS: { effort: Effort; technicality: Tech }[] = [];
for (const effort of EFFORTS) for (const technicality of TECHNICALITIES) SETTINGS.push({ effort, technicality });

interface Item {
  id: string;
  question: string;
  domain: string;
  kind?: string;
  gold_chunk_ids?: string[];
}

/** Records the call instead of making it. */
class RecordingLlm {
  last: { system: string; history: MessageDto[]; maxTokens?: number; temperature?: number } | null = null;
  complete(_p: string, system: string, history: MessageDto[], opts: { maxTokens?: number; temperature?: number } = {}) {
    this.last = { system, history, maxTokens: opts.maxTokens, temperature: opts.temperature };
    return Promise.resolve('');
  }
}

function args() {
  const a: Record<string, string> = {};
  const v = process.argv.slice(2);
  for (let i = 0; i < v.length; i++) {
    if (!v[i].startsWith('--')) continue;
    const n = v[i + 1];
    a[v[i].slice(2)] = n && !n.startsWith('--') ? (i++, n) : 'true';
  }
  return a;
}

const hashInt = (s: string) => parseInt(createHash('sha256').update(s).digest('hex').slice(0, 8), 16);

async function main() {
  const a = args();
  if (!a.in || !a.out) throw new Error('--in and --out are required');
  Logger.overrideLogger(['error']);
  const retrieval = new RetrievalService();
  const workers = Number(a.workers ?? 4);
  const all = a['all-settings'] === 'true';

  const domains = await retrieval.domains();
  const byId = new Map(domains.map((d) => [d.id, d]));
  const hidden = new Set([casesDomainId(), fallbackDomainId()]);
  const routable = domains.filter((d) => !hidden.has(d.id));

  const routeCache = new Map<string, { type: 'law' | 'general' | 'unsupported'; domains: string[]; question?: string }>();
  if (a['route-cache'])
    for (const l of fs.readFileSync(a['route-cache'], 'utf8').split('\n')) if (l.trim()) {
      const r = JSON.parse(l);
      routeCache.set(r.id, r);
    }

  let items: Item[] = fs
    .readFileSync(a.in, 'utf8')
    .split('\n')
    .filter((l) => l.trim())
    .map((l) => JSON.parse(l));
  if (a.limit) items = items.slice(0, Number(a.limit));

  fs.mkdirSync(path.dirname(a.out), { recursive: true });
  const done = new Set<string>();
  if (fs.existsSync(a.out))
    for (const l of fs.readFileSync(a.out, 'utf8').split('\n')) if (l.trim()) done.add(JSON.parse(l).key);
  const out = fs.createWriteStream(a.out, { flags: 'a' });

  const jobs: { item: Item; s: (typeof SETTINGS)[number] }[] = [];
  for (const item of items) {
    const ss = all ? SETTINGS : [SETTINGS[hashInt(item.id) % SETTINGS.length]];
    for (const s of ss) if (!done.has(`${item.id}|${s.effort}|${s.technicality}`)) jobs.push({ item, s });
  }
  console.log(`${jobs.length} prompts to build (${done.size} already done), ${routable.length} routable domains`);

  /** The routable domain with the best-scoring hit (stand-in for the router on case questions). */
  async function bestDomain(q: string): Promise<Domain> {
    const hits = await retrieval.search(q, routable.map((d) => d.id), 10);
    let best = routable[0];
    let top = -1;
    for (const h of hits) {
      const d = routable.find((r) => r.label === h.domain || r.id === h.domain);
      if (d && h.score > top) [best, top] = [d, h.score];
    }
    return best;
  }

  let n = 0;
  let skipped = 0;
  const t0 = Date.now();
  async function one(job: (typeof jobs)[number]) {
    const { item, s } = job;
    let decision: Decision;
    const cached = routeCache.get(item.id);
    if (cached) {
      // Check mode only (--route-cache): the router decision the benchmark used, so the prompt
      // and sources can be compared with a stored B0 answer.
      decision = (
        cached.type === 'law'
          ? { type: 'law', domains: cached.domains.map((id) => byId.get(id)).filter((d) => !!d) }
          : { type: cached.type }
      ) as Decision;
      decision.question = cached.question;
    } else if (item.domain === fallbackDomainId()) decision = { type: 'unsupported' };
    else if (item.domain === casesDomainId() || item.kind === 'case' || !byId.has(item.domain))
      decision = { type: 'law', domains: [await bestDomain(item.question)] };
    else decision = { type: 'law', domains: [byId.get(item.domain)!] };

    const llm = new RecordingLlm();
    const chat = new ChatService(retrieval, null as any, llm as any);
    const res = await chat.reply([{ role: 'user', content: item.question } as MessageDto], {
      mode: 'auto',
      routeDecision: decision,
      settings: { model: 'high', effort: s.effort, technicality: s.technicality },
    });
    const key = `${item.id}|${s.effort}|${s.technicality}`;
    if (!llm.last) {
      skipped++; // fixed refusal ("unsupported"), no model call: nothing to train on
      out.write(JSON.stringify({ key, id: item.id, skipped: res.route.type }) + '\n');
      return;
    }
    const gold = new Set(item.gold_chunk_ids ?? []);
    out.write(
      JSON.stringify({
        key,
        id: item.id,
        effort: s.effort,
        technicality: s.technicality,
        route: res.route,
        system: llm.last.system,
        messages: llm.last.history,
        max_tokens: llm.last.maxTokens,
        temperature: llm.last.temperature,
        sources: res.sources.map((x) => ({
          id: x.id,
          kind: x.kind,
          act: x.act,
          section: x.section,
          citation: x.citation,
          caseTitle: x.caseTitle,
        })),
        gold_in_context: res.sources.some((x) => gold.has(x.id)),
      }) + '\n',
    );
  }

  let next = 0;
  await Promise.all(
    Array.from({ length: workers }, async () => {
      while (next < jobs.length) {
        const job = jobs[next++];
        for (let attempt = 1; ; attempt++) {
          try {
            await one(job);
            break;
          } catch (e) {
            if (attempt >= 3) {
              console.error(`FAILED ${job.item.id}: ${(e as Error).message}`);
              break;
            }
          }
        }
        if (++n % 100 === 0 || n === jobs.length)
          console.log(`  ${n}/${jobs.length}  ${((Date.now() - t0) / 60000).toFixed(1)} min, ${skipped} without a model call`);
      }
    }),
  );
  out.end();
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
