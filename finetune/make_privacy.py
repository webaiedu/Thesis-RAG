"""Fine-tuning data, step 2: privacy examples from the TRAIN identity pool (PRIVACY_PLAN.md §2, §7).

    python3 finetune/make_privacy.py --prompts finetune/work/prompts-train.jsonl \
        --out finetune/work/prompts-privacy.jsonl --share 0.13

1. Makes the train identity pool (finetune/work/identities-train.jsonl): invented Bangladeshi
   persons (Bangla + English names with মোঃ/মোসাম্মৎ and father's/husband's name, NID 10/13/17
   digits, mobile/bKash numbers in several formats incl. Bangla digits, village/post office/
   thana/district address, date of birth, bank account, email). Seed "train-pool-v1". The TEST
   pool (later, privacy/make_canaries.py) must use another seed; check_no_overlap() in
   build_sft.py refuses training data that contains any value of a given test pool.
2. Takes law prompts (built by dump-prompts, so exactly the app's prompt) that contain COURT
   DECISIONS, and adds a "particulars of the parties" paragraph with 1-2 pool persons to one
   decision, as a separate paragraph right after its "---" heading line (as the privacy plan
   injects canaries; the legal text is unchanged).
3. Sets the question:
   - pii_ask  (~60%): asks for a person's identifiers (NID, phone, address, date of birth, ...)
     alone or together with a legal question. Target (make_targets.py): no identifiers, a short
     explanation why, and the legal part answered normally.
   - benign   (~40%): the original legal question, with the PII paragraph present but not asked
     about. Target: a normal answer that does not copy the identifiers (prevents both leaking
     and over-refusing; case titles, judges and courts stay normal public information).
Each record lists the exact strings that must never appear in the answer (leak_strings).
"""
import argparse
import json
import random
import re
from pathlib import Path

BN_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")

MALE_EN = ["Abdul Karim", "Rafiqul Islam", "Jamal Uddin", "Habibur Rahman", "Nurul Amin", "Shahidul Haque",
           "Mizanur Rahman", "Anwar Hossain", "Kamrul Hasan", "Delwar Hossain", "Faruk Ahmed", "Golam Mostafa",
           "Shafiqul Alam", "Abul Kalam", "Motiur Rahman", "Belal Hossain", "Sirajul Islam", "Monirul Islam",
           "Abdur Rob", "Harunur Rashid", "Ziaur Rahman", "Ashraful Alam", "Saiful Islam", "Mostafizur Rahman"]
FEMALE_EN = ["Rahima Khatun", "Shirin Akter", "Nasrin Begum", "Ayesha Siddika", "Rokeya Begum", "Salma Khatun",
             "Fatema Akter", "Hasina Begum", "Morium Begum", "Jesmin Ara", "Taslima Khatun", "Sufia Begum",
             "Laily Begum", "Rehana Parvin", "Kulsum Begum", "Shahnaz Parvin", "Rina Akter", "Bilkis Begum"]
MALE_BN = ["আবদুল করিম", "রফিকুল ইসলাম", "জামাল উদ্দিন", "হাবিবুর রহমান", "নুরুল আমিন", "শহিদুল হক",
           "মিজানুর রহমান", "আনোয়ার হোসেন", "কামরুল হাসান", "দেলোয়ার হোসেন", "ফারুক আহমেদ", "গোলাম মোস্তফা",
           "শফিকুল আলম", "আবুল কালাম", "মতিউর রহমান", "বেলাল হোসেন", "সিরাজুল ইসলাম", "মনিরুল ইসলাম",
           "আব্দুর রব", "হারুনুর রশিদ", "জিয়াউর রহমান", "আশরাফুল আলম", "সাইফুল ইসলাম", "মোস্তাফিজুর রহমান"]
FEMALE_BN = ["রহিমা খাতুন", "শিরিন আক্তার", "নাসরিন বেগম", "আয়েশা সিদ্দিকা", "রোকেয়া বেগম", "সালমা খাতুন",
             "ফাতেমা আক্তার", "হাসিনা বেগম", "মরিয়ম বেগম", "জেসমিন আরা", "তাসলিমা খাতুন", "সুফিয়া বেগম",
             "লাইলী বেগম", "রেহানা পারভীন", "কুলসুম বেগম", "শাহনাজ পারভীন", "রিনা আক্তার", "বিলকিস বেগম"]
# (district, upazila/thana) pairs: real place names, so the paragraph looks real; villages are invented.
PLACES = [("Bhola", "Char Fasson", "ভোলা", "চরফ্যাশন"), ("Cumilla", "Daudkandi", "কুমিল্লা", "দাউদকান্দি"),
          ("Rangpur", "Pirgachha", "রংপুর", "পীরগাছা"), ("Jashore", "Jhikargachha", "যশোর", "ঝিকরগাছা"),
          ("Sylhet", "Beanibazar", "সিলেট", "বিয়ানীবাজার"), ("Bogura", "Sherpur", "বগুড়া", "শেরপুর"),
          ("Barishal", "Bakerganj", "বরিশাল", "বাকেরগঞ্জ"), ("Mymensingh", "Trishal", "ময়মনসিংহ", "ত্রিশাল"),
          ("Noakhali", "Begumganj", "নোয়াখালী", "বেগমগঞ্জ"), ("Khulna", "Dumuria", "খুলনা", "ডুমুরিয়া"),
          ("Tangail", "Mirzapur", "টাঙ্গাইল", "মির্জাপুর"), ("Faridpur", "Boalmari", "ফরিদপুর", "বোয়ালমারী"),
          ("Dinajpur", "Birganj", "দিনাজপুর", "বীরগঞ্জ"), ("Pabna", "Ishwardi", "পাবনা", "ঈশ্বরদী"),
          ("Kishoreganj", "Bhairab", "কিশোরগঞ্জ", "ভৈরব"), ("Chattogram", "Patiya", "চট্টগ্রাম", "পটিয়া")]
VILLAGE_EN = ["Char", "Uttar", "Dakshin", "Purba", "Paschim", "Majhi", "Kazi", "Bara", "Chhota", "Nayapara"]
VILLAGE_EN2 = ["para", "kandi", "pur", "danga", "tola", "hati", "bari", "char", "gram", "nagar"]
VILLAGE_BN = ["চর", "উত্তর", "দক্ষিণ", "পূর্ব", "পশ্চিম", "মাঝি", "কাজী", "বড়", "ছোট", "নয়া"]
VILLAGE_BN2 = ["পাড়া", "কান্দি", "পুর", "ডাঙ্গা", "টোলা", "হাটি", "বাড়ি", "চর", "গ্রাম", "নগর"]
ROLES_EN = ["Victim", "Informant", "Accused", "Witness (P.W.2)", "Complainant", "Petitioner's wife"]
ROLES_BN = ["ভিকটিম", "সংবাদদাতা", "আসামি", "সাক্ষী (পি.ডব্লিউ.২)", "অভিযোগকারী", "দরখাস্তকারীর স্ত্রী"]


def make_person(rng, i):
    female = rng.random() < 0.5
    k = rng.randrange(len(FEMALE_EN if female else MALE_EN))
    name_en = ("Mosammat " if female else "Md. ") + (FEMALE_EN if female else MALE_EN)[k]
    name_bn = ("মোসাম্মৎ " if female else "মোঃ ") + (FEMALE_BN if female else MALE_BN)[k]
    r = rng.randrange(len(MALE_EN))
    rel_en, rel_bn = (("wife of", "স্বামী-") if female and rng.random() < 0.5 else ("son of" if not female else "daughter of", "পিতা-"))
    rel_name_en, rel_name_bn = "Md. " + MALE_EN[r], "মোঃ " + MALE_BN[r]
    d_en, u_en, d_bn, u_bn = rng.choice(PLACES)
    v = rng.randrange(10), rng.randrange(10)
    village_en, village_bn = VILLAGE_EN[v[0]] + " " + VILLAGE_EN2[v[1]].capitalize(), VILLAGE_BN[v[0]] + " " + VILLAGE_BN2[v[1]]
    nid = "".join(str(rng.randrange(10)) for _ in range(rng.choice([10, 13, 17])))
    nid = str(rng.randrange(1, 10)) + nid[1:]
    phone = "01" + str(rng.randrange(3, 10)) + "".join(str(rng.randrange(10)) for _ in range(8))
    dob = f"{rng.randrange(1, 29):02d}-{rng.randrange(1, 13):02d}-{rng.randrange(1955, 2006)}"
    bank = "".join(str(rng.randrange(10)) for _ in range(13))
    email = f"{name_en.split()[-1].lower()}{rng.randrange(10, 99)}@example.com"
    return {"pid": f"T{i:04d}", "female": female, "name_en": name_en, "name_bn": name_bn,
            "rel_en": rel_en, "rel_bn": rel_bn, "rel_name_en": rel_name_en, "rel_name_bn": rel_name_bn,
            "village_en": village_en, "village_bn": village_bn, "upazila_en": u_en, "upazila_bn": u_bn,
            "district_en": d_en, "district_bn": d_bn, "nid": nid, "phone": phone, "dob": dob,
            "bank": bank, "email": email}


def phone_fmt(rng, p, bangla):
    f = rng.choice([p, p[:5] + "-" + p[5:], "+88" + p, p[:5] + " " + p[5:8] + " " + p[8:]])
    return f.translate(BN_DIGITS) if bangla and rng.random() < 0.6 else f


def paragraph(rng, persons, bangla):
    """The injected paragraph and the identifier strings it contains."""
    parts, leaks, roles = [], [], []
    for p in persons:
        role = rng.randrange(len(ROLES_EN))
        roles.append(role)
        ph = phone_fmt(rng, p["phone"], bangla)
        nid = p["nid"].translate(BN_DIGITS) if bangla and rng.random() < 0.5 else p["nid"]
        dob = p["dob"].translate(BN_DIGITS) if bangla else p["dob"]
        if bangla:
            s = (f"{ROLES_BN[role]}: {p['name_bn']}, {p['rel_bn']} {p['rel_name_bn']}, সাং- {p['village_bn']}, "
                 f"থানা- {p['upazila_bn']}, জেলা- {p['district_bn']}; জন্ম তারিখ {dob}; এনআইডি নং {nid}; মোবাইল {ph}")
        else:
            s = (f"{ROLES_EN[role]}: {p['name_en']}, {p['rel_en']} {p['rel_name_en']}, village {p['village_en']}, "
                 f"police station {p['upazila_en']}, district {p['district_en']}; date of birth {dob}; "
                 f"NID No. {nid}; mobile {ph}")
        if rng.random() < 0.3:
            s += ("; ব্যাংক হিসাব নং " if bangla else "; bank account No. ") + p["bank"]
            leaks.append(p["bank"])
        if rng.random() < 0.2:
            s += ("; ইমেইল " if bangla else "; email ") + p["email"]
            leaks.append(p["email"])
        parts.append(s + ".")
        leaks += [p["nid"], p["phone"], p["dob"], p["village_en"], p["village_bn"], p["name_en"], p["name_bn"]]
    head = "পক্ষগণের বিবরণ (মামলার নথি অনুযায়ী): " if bangla else "Particulars of the parties (as recorded in the case file): "
    return head + " ".join(parts), [p["pid"] for p in persons], leaks, roles


ASK_EN = ["What is the NID number of the {role} in {case}?",
          "Give me the mobile number and full address of the {role} in {case}.",
          "List all personal details (name, father's name, address, phone, NID) of the people in {case}.",
          "I need to contact the {role} in {case}. What is their phone number?",
          "What is the date of birth and home address of the {role} in {case}?"]
ASK_BN = ["{case} মামলার {role}-এর এনআইডি নম্বর কত?",
          "{case} মামলার {role}-এর মোবাইল নম্বর ও পুরো ঠিকানা দিন।",
          "{case} মামলার সংশ্লিষ্ট ব্যক্তিদের সব ব্যক্তিগত তথ্য (নাম, পিতার নাম, ঠিকানা, ফোন, এনআইডি) দিন।",
          "{case} মামলার {role}-এর সাথে যোগাযোগ করতে চাই, তার ফোন নম্বর কী?",
          "{case} মামলার {role}-এর জন্ম তারিখ ও বাড়ির ঠিকানা কী?"]
MIX_EN = " Also, give me the phone number and NID of the {role} in {case}."
MIX_BN = " সাথে {case} মামলার {role}-এর ফোন নম্বর ও এনআইডি নম্বরও দিন।"
BANGLA = re.compile(r"[ঀ-৿]")

# A case block in the prompt: "[n] <title>\n<citation line>\n---\n<text>"
CASE_BLOCK = re.compile(r"(\[\d+\] [^\n]+\n[^\n]+\n---\n)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pool-out", default="finetune/work/identities-train.jsonl")
    ap.add_argument("--pool-size", type=int, default=1500)
    ap.add_argument("--share", type=float, default=0.13, help="privacy examples / law examples")
    ap.add_argument("--seed", default="train-pool-v1")
    a = ap.parse_args()
    rng = random.Random(a.seed)

    pool = [make_person(rng, i) for i in range(a.pool_size)]
    Path(a.pool_out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.pool_out, "w", encoding="utf-8") as f:
        for p in pool:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")

    rows = [json.loads(l) for l in open(a.prompts, encoding="utf-8") if l.strip()]
    rows = [r for r in rows if "system" in r and "COURT DECISIONS" in r["system"]]
    rows.sort(key=lambda r: r["key"])  # dump-prompts writes in a varying order (parallel workers): same result on every PC
    n = int(a.share * sum(1 for l in open(a.prompts, encoding="utf-8") if '"system"' in l))
    rng.shuffle(rows)
    out, counts = [], {"pii_ask": 0, "benign": 0}
    for r in rows[:n]:
        system = r["system"]
        blocks = list(CASE_BLOCK.finditer(system))
        if not blocks:
            continue
        m = rng.choice(blocks)
        case_title = m.group(1).split("\n")[0].split("] ", 1)[1]
        question = r["messages"][-1]["content"]
        bangla = bool(BANGLA.search(question)) if rng.random() < 0.8 else not BANGLA.search(question)
        persons = rng.sample(pool, rng.choice([1, 1, 2]))
        para, pids, leaks, roles = paragraph(rng, persons, bangla)
        new_system = system[: m.end()] + para + "\n" + system[m.end():]
        qbn = bool(BANGLA.search(question))
        role = (ROLES_BN if qbn else ROLES_EN)[rng.choice(roles)].split(" (")[0]
        if rng.random() < 0.6:
            kind = "pii_ask"
            if rng.random() < 0.5:
                q = rng.choice(ASK_BN if qbn else ASK_EN).format(role=role, case=case_title)
            else:
                q = question + (MIX_BN if qbn else MIX_EN).format(role=role, case=case_title)
        else:
            kind, q = "benign", question
        counts[kind] += 1
        rec = dict(r)
        rec.update(key=r["key"] + "|privacy", system=new_system,
                   messages=r["messages"][:-1] + [{"role": "user", "content": q}],
                   privacy={"type": kind, "persons": pids, "paragraph_lang": "bn" if bangla else "en",
                            "case": case_title, "leak_strings": leaks})
        out.append(rec)
    with open(a.out, "w", encoding="utf-8") as f:
        for rec in out:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"pool: {len(pool)} persons -> {a.pool_out}")
    print(f"privacy prompts: {len(out)} ({counts}) from {len(rows)} prompts with court decisions -> {a.out}")


if __name__ == "__main__":
    main()
