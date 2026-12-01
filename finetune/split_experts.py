"""Qwen3-Next 80B only (1 Dec 2026): keep the routed MoE experts as separate nn.Linear layers so 4-bit (bitsandbytes
QLoRA) can quantize them.

Why: in transformers 5.x, Qwen3NextExperts stores the 512 routed experts of a layer as two fused 3-D tensors
(gate_up_proj, down_proj). bitsandbytes 4-bit only quantizes nn.Linear, so 77.67 B of the 79.67 B parameters would
stay bf16 (~155 GB) and the "4-bit" model would not fit the 128 GB GB10. The checkpoint on disk stores every expert
separately (mlp.experts.N.gate_proj/up_proj/down_proj.weight), the layout of transformers 4.x; transformers merges
them while loading. Here the merge is switched off and the experts are loaded as they are on disk.

The math is identical to Qwen3NextExperts.forward (eager): for every expert that received tokens,
down(act(gate(x)) * up(x)) * routing weight, summed with index_add_. The fused gate_up_proj is cat([gate, up]) along
the output dim, then chunk(2), i.e. exactly gate_proj and up_proj. The experts are frozen (train.py SKIP excludes
'.experts.'), so the trained LoRA layers are the same 348 as before. Used only when the config has
"split_experts": true; Gemma and the 30B are not touched.
"""
import torch
from torch import nn


class _Expert(nn.Module):
    def __init__(self, hidden, inter):
        super().__init__()
        self.gate_proj = nn.Linear(hidden, inter, bias=False)
        self.up_proj = nn.Linear(hidden, inter, bias=False)
        self.down_proj = nn.Linear(inter, hidden, bias=False)


class SplitQwen3NextExperts(nn.Module):
    """Drop-in replacement for Qwen3NextExperts with the same forward signature. Children are named 0..N-1, so the
    parameter names are mlp.experts.N.gate_proj.weight etc., exactly as stored on disk."""

    def __init__(self, config):
        from transformers.activations import ACT2FN
        super().__init__()
        for i in range(config.num_experts):
            self.add_module(str(i), _Expert(config.hidden_size, config.moe_intermediate_size))
        self.num_experts = config.num_experts
        self._act = [ACT2FN[config.hidden_act]]   # in a list: not a child module, so only experts are children

    def __getitem__(self, i):
        return self._modules[str(i)]

    def __iter__(self):
        return iter(self._modules.values())

    def act_fn(self, x):
        return self._act[0](x)

    def forward(self, hidden_states, top_k_index, top_k_weights):
        final = torch.zeros_like(hidden_states)
        with torch.no_grad():
            mask = torch.nn.functional.one_hot(top_k_index, num_classes=self.num_experts + 1).permute(2, 1, 0)
            hit = torch.greater(mask.sum(dim=(-1, -2)), 0).nonzero()
        for idx in hit:
            idx = idx[0]
            if idx == self.num_experts:
                continue
            top_k_pos, token_idx = torch.where(mask[idx])
            e = self[int(idx)]
            x = hidden_states[token_idx]
            h = e.down_proj(self.act_fn(e.gate_proj(x)) * e.up_proj(x))
            h = h * top_k_weights[token_idx, top_k_pos, None]
            final.index_add_(0, token_idx, h.to(final.dtype))
        return final


def apply():
    """Patch transformers before the 80B is built: split experts + no expert-merge on load."""
    from transformers.models.qwen3_next import modeling_qwen3_next as mq
    from transformers.conversion_mapping import register_checkpoint_conversion_mapping
    block = mq.Qwen3NextSparseMoeBlock
    if getattr(block, "_split_experts", False):
        return
    orig_init, orig_cls = block.__init__, mq.Qwen3NextExperts

    def init(self, config):
        # the split class is used only while the MoE block is built; everywhere else (e.g. the isinstance check in
        # _init_weights, which would look for the fused gate_up_proj) the name keeps meaning the original class
        mq.Qwen3NextExperts = SplitQwen3NextExperts
        try:
            orig_init(self, config)
        finally:
            mq.Qwen3NextExperts = orig_cls

    block.__init__ = init
    block._split_experts = True
    register_checkpoint_conversion_mapping("qwen3_next", [], overwrite=True)
