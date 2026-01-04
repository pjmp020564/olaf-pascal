# Recursive Language Models (RLM) — Dossier

## Canonical MIT sources

- **Paper (arXiv HTML)**
  - https://arxiv.org/html/2512.24601v1
- **Paper (arXiv abstract)**
  - https://arxiv.org/abs/2512.24601
- **Author blog post (earlier write-up)**
  - https://alexzhang13.github.io/blog/2025/rlm/

### Citation (arXiv)

```bibtex
@misc{zhang2025recursivelanguagemodels,
  title={Recursive Language Models},
  author={Alex L. Zhang and Tim Kraska and Omar Khattab},
  year={2025},
  eprint={2512.24601},
  archivePrefix={arXiv},
  primaryClass={cs.AI},
  url={https://arxiv.org/abs/2512.24601}
}
```

### Citation (blog)

```bibtex
@article{zhang2025rlm,
  title = "Recursive Language Models",
  author = "Zhang, Alex and Khattab, Omar",
  year = "2025",
  month = "October",
  url = "https://alexzhang13.github.io/blog/2025/rlm/"
}
```

## What is an RLM (concept)

An **RLM (Recursive Language Model)** is an inference-time wrapper around a base LLM where:

- The **full user prompt / long context is stored outside the model** (e.g., in a Python REPL as a variable).
- A **root LM** sees only small amounts of context at a time (metadata + selective peeks).
- The root LM can:
  - Write code to **search/filter/chunk** the external prompt.
  - Spawn **sub-LLM calls** on selected slices.
  - Aggregate results programmatically.

This is positioned as a general-purpose method to scale effective input/output length and reduce degradation from **context rot**.

## Core mechanism (how it works)

Typical pattern (per paper/blog):

- A REPL environment is initialized.
- The long prompt is stored as a variable (e.g., `PP`).
- The root LM is instructed to use code execution to:
  - Inspect `PP` selectively.
  - Use string/regex searches.
  - Chunk the prompt.
  - Call sub-LMs (or sub-RLMs) over chunks.
- The answer is returned via a structured convention (the paper mentions tags like `FINAL(...)` / `FINAL_VAR(...)`).

## Evidence/claims (high-level)

From the paper/blog:

- RLMs can maintain strong performance even when the underlying “raw context” is extremely large (reported at 10M+ tokens).
- RLMs can outperform several baselines on long-context tasks (including compaction/summarization and retrieval-style approaches), with comparable or lower cost depending on implementation.

## Observed emergent behaviors in trajectories (paper §3.1)

- **Code-first filtering**: root LM uses regex/keyword priors to narrow search space.
- **Chunking + recursion**: root LM chunks the context and delegates to sub-LMs.
- **Verification**: sub-LMs used for answer checking (sometimes redundantly increasing cost).
- **Long outputs via variables**: assembling large outputs outside the base model’s token limits.

## Official implementation(s)

- **Reference implementation**
  - https://github.com/alexzhang13/rlm
- **Minimal implementation**
  - https://github.com/alexzhang13/rlm-minimal

## Community / independent implementations

- https://github.com/ysz/recursive-llm

## “RLM v2” / follow-ups (disambiguation)

- No canonical “Recursive Language Models v2” (MIT) paper was found.
- Many “RLM v2” search hits refer to unrelated acronyms/products.

### Notable variant: Prime Intellect `RLMEnv`

Prime Intellect describes and ships an RLM-style scaffold variant:

- **Article**: https://www.primeintellect.ai/blog/rlm
- **Implementation**: https://github.com/PrimeIntellect-ai/verifiers/blob/main/verifiers/envs/experimental/rlm_env.py

Key deltas described in their article:

- Tools beyond Python REPL are usable **only by sub-LLMs** (to keep tool-output tokens away from the root LM).
- Sub-LLM calls can be **batched/parallelized** via `llm_batch`.
- The rollout ends only when an **answer variable** is marked ready (e.g., `answer = {"content": "", "ready": False}` updated over time).

## Related work (as framed by the paper)

### Long-context by changing the model architecture

- Approaches that extend context by architecture/training changes (e.g., ALiBi / YaRN-like directions).

### Scaffolds that manage context outside the model

- **Lossy context management (summarize/truncate)**
  - Examples mentioned in the paper include MemWalker, ReSum.
- **Memory hierarchy scaffolds**
  - Examples mentioned include MemGPT, mem0, and hierarchical memory approaches.

### Recursive task decomposition / multi-call agents

- Approaches where the model chooses subcalls/recursion for problem solving, but often still cannot scale input beyond the base model’s context.
- The paper mentions: THREAD, DisCIPL, ReDel, Context Folding, AgentFold, and others.

## Practical interpretation (when RLM-style scaffolds shine)

- Very large documents or corpora (PDFs, datasets, logs).
- Long-horizon research and codebase analysis.
- Tool-heavy agents (where tool outputs would bloat the main context).

## Extra reading / secondary writeups

- MarkTechPost overview (includes Prime Intellect mentions):
  - https://www.marktechpost.com/2026/01/02/recursive-language-models-rlms-from-mits-blueprint-to-prime-intellects-rlmenv-for-long-horizon-llm-agents/
