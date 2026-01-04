# RLM GitHub Implementations: Reusable & Extractable Components

## What you can reuse / extract from the GitHub implementations

Below is a **practical "extraction map"** based on what's actually in the repos (not just the README).

---

# 1) From `alexzhang13/rlm` (most "library-like")

This repo is already structured like a reusable package. The highest-value reusable parts:

## A) **Core orchestration (`RLM`)**
- **File**: `rlm/core/rlm.py`
- **Why reuse**: it's a clean, modular "outer loop":
  - spawns a per-call environment (`BaseEnv`)
  - spawns a per-call LM router (`LMHandler`)
  - iterates `max_iterations`
  - extracts code blocks + executes them
  - checks `FINAL(...)` / `FINAL_VAR(...)`
- **What to extract**:
  - A stable `RLM` API surface (constructor args + `completion()` signature)
  - The iteration loop + lifecycle pattern (`_spawn_completion_context`)

## B) **Environment abstraction + concrete environments**
- **Interface**: `rlm/environments/base_env.py` (`BaseEnv`, `IsolatedEnv`, `NonIsolatedEnv`)
- **Concrete envs**:
  - `rlm/environments/local_repl.py`
  - `rlm/environments/docker_repl.py`
  - (also `modal_repl.py`)
- **Why reuse**:
  - The abstraction boundary is correct: `setup()`, `load_context()`, `execute_code()`
  - The env owns "persistent state" (locals/globals) which is the key RLM trick
- **What to extract**:
  - `BaseEnv` interface (keep this stable)
  - One "reference" env:
    - `LocalREPL` is great for dev
    - `DockerREPL` is great for safer prod-ish usage
  - The idea of **tracking sub-LLM calls** within `REPLResult` (this is essential for analysis/cost)

## C) **LM routing as a service (`LMHandler` + comms)**
- **Files**:
  - `rlm/core/lm_handler.py` (threaded TCP server that accepts single or batched requests)
  - `rlm/core/comms_utils.py` (protocol)
- **Why reuse**:
  - It cleanly solves a real problem: env subprocess/container needs to call LLMs without embedding keys/providers inside the env.
  - Supports `llm_query_batched` concurrency (important for scaling).
- **Extraction candidate**:
  - Generalize into `LLMRouter` / `LLMCallBroker` component usable by any sandbox.
- **What I would change if extracting**:
  - Make the protocol transport pluggable (TCP vs HTTP) depending on env type.
  - Decouple "provider clients" from the handler (so you can swap OpenAI/LiteLLM/Anthropic without touching core).

## D) **Structured types + serialization**
- **File**: `rlm/core/types.py`
- **Why reuse**:
  - A strong center for:
    - `RLMIteration`, `REPLResult`, `RLMChatCompletion`, usage summaries, metadata
  - Has `_serialize_value()` to keep logs JSON-safe.
- **Extraction**:
  - Keep these dataclasses and JSON serialization as your "core telemetry schema".

## E) **Tracing / logging**
- **File**: `rlm/logger/rlm_logger.py`
- **Why reuse**:
  - JSONL is perfect for offline analysis and visualization.
  - The file naming scheme (`timestamp` + short `uuid`) is practical.
- **Extraction**:
  - Treat this as a generic "trajectory logger".
- **Optional**: `rlm/logger/verbose.py` for terminal UX (nice, but not core).

## F) **Parsing + prompt building**
- **Files**:
  - `rlm/utils/parsing.py` (find ```repl blocks, parse FINAL markers, format iteration back into chat)
  - `rlm/utils/prompts.py` (system prompt builder + metadata)
- **What to reuse**:
  - `find_code_blocks`, `find_final_answer`, `format_iteration` are reusable primitives.
- **What to *not* hard-extract as-is**:
  - The system prompt is opinionated and will diverge across your use-cases; extract the **prompt-building interface**, not the literal prompt text.

---

# 2) From `alexzhang13/rlm-minimal` (good for concept isolation)

This repo is less "production," more "teaching code". Still useful:

## A) **Minimal RLM loop (`RLM_REPL`)**
- **File**: `rlm/rlm_repl.py`
- **Use**: reference implementation for a simplest-possible outer loop.

## B) **REPL environment with sub-LM**
- **File**: `rlm/repl.py`
- **Reuse idea**:
  - The "REPL holds context; helper functions call sub-LM; return via `FINAL_VAR`" pattern.
- **But**: it mixes concerns (provider access + env + safety policy). If extracting, you'd split:
  - env execution
  - llm calling
  - parsing/formatting
  - logging

---

# 3) From `ysz/recursive-llm` (good engineering choices)

This implementation has one standout piece you can steal even if you don't adopt the whole repo:

## A) **Restricted execution engine**
- **File**: `src/rlm/repl.py`
- Uses `RestrictedPython` to sandbox execution and truncate output.
- **Why it's valuable**:
  - Safer than permissive `exec` for many environments.
  - Cleaner "executor" abstraction (`REPLExecutor.execute(code, env)`).
- **Best extraction**:
  - Lift the executor as a standalone module:
    - `repl_executor.py`
    - `REPLError`
    - output truncation policy
- **How it composes with `alexzhang13/rlm`**:
  - Keep `BaseEnv` / `LocalREPL` orchestration but implement `execute_code()` using `RestrictedPython` instead of raw `exec`.

## B) **Parser**
- **File**: `src/rlm/parser.py`
- **Why reuse**: It has robust patterns for triple-quoted answers and `FINAL_VAR(var)` lookup.
- This is easy to merge with `alexzhang13/rlm` parsing utilities.

## C) **Provider abstraction via LiteLLM**
- Repo notes it's "built on LiteLLM".
- **Extraction**: a provider adapter layer is reusable, but only if you want "any model backend" quickly.
  - If your stack already has provider abstractions, keep yours.

---

# 4) From Prime Intellect `RLMEnv` (design ideas more than code reuse)

- **File**: `verifiers/envs/experimental/rlm_env.py`
- This is large and tightly coupled to their environment framework, but the **design choices are reusable**:

## Extractable ideas
- **Tool isolation**: root LM never sees tool outputs; only sub-LLMs use tools.
- **Batch subcalls**: a first-class `llm_batch` function.
- **Answer via environment variable**: avoids brittle "final marker" parsing; rollout ends when `answer["ready"] = True`.

If you're building your own RLM scaffold, these are excellent "v2" upgrades conceptually.

---

# Recommended "Reusable Core" package boundaries

If you want something you can reuse across SDLC agents / long-context tasks, extract along these seams:

## 1) `rlm_core/types`
- `RLMIteration`, `REPLResult`, `UsageSummary`, serialization helpers.

## 2) `rlm_core/orchestrator`
- `RLM` outer loop (from `alexzhang13/rlm`), but **no provider specifics**.

## 3) `rlm_core/env`
- `BaseEnv` + `LocalREPL` + `DockerREPL`
- Put all "context storage + helper functions" here (`llm_query`, `llm_query_batched`, maybe future `tools`).

## 4) `rlm_core/llm_router`
- `LMHandler` + comms protocol (socket/HTTP)
- Provider adapters live behind `BaseLM`-like interface.

## 5) `rlm_core/parsing`
- `find_code_blocks`, `parse_final`, `format_iteration`
- Keep prompt-building separate.

## 6) `rlm_core/telemetry`
- JSONL trajectory logger (from `RLMLogger`)

---

# What I would *not* extract verbatim

- **Full system prompts** (`prompts.py`): extract the *API* to build prompts, but keep prompts customizable per domain.
- **Provider-specific clients**: keep adapter interfaces, but implementation depends on your infra (OpenAI direct, LiteLLM, etc.).
- **UI visualizers** (unless you actively need them now): useful later, not core.

---

# One important practical note: licensing
Before copying code, confirm the license of each repo:
- If you only "reuse ideas," no issue.
- If you "copy code," you must respect the license (MIT/Apache/etc.).  
If you tell me which repo(s) you want to actually import code from (vs re-implement), I can check license files/headers and recommend the safest path.

---

## Status
- **Complete**: Identified concrete reusable/extractable components across the GitHub implementations and the best boundaries to extract them into a reusable core.
