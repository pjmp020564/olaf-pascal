# Post-SDLC with Agentic GenAI: A Structured Position Paper

## 1. Purpose

Most current discourse frames Generative AI (GenAI) and agentic AI as a way to **improve the existing SDLC** (faster coding, better tests, quicker reviews). This document argues the disruptive question is different:

- If GenAI agents can build software **faster**, **better**, and **cheaper** than human teams—often by redesigning work end-to-end rather than “automating steps”—do we still need an SDLC at all?
- Do we still need today’s *tools, languages, testing practices, CI/CD, operations, and monitoring* in their current form?

This is not a prediction that SDLC disappears overnight; it is a structured hypothesis that the **reason SDLC exists** changes when key constraints (knowledge, time, cost) are weakened.

---

## 2. What “SDLC improvement” research focuses on today

A representative research pattern is:

- **Define GenAI augmentation forms** (copilots, teammates, etc.) and map them onto software engineering activities.
- **Treat the SDLC as fixed**, and measure whether GenAI makes each step faster or higher quality.

Examples:

- **Roadmapping GenAI augmentation of software engineering**: identifies multiple “forms” of augmentation and future research directions for software engineering impacted by GenAI. [1]
- **Agentic programming surveys**: describe LLM-based coding agents that plan, use tools (compiler/debugger/VCS), and iterate with feedback. [2]
- **Multi-agent systems for software engineering**: surveys multi-agent frameworks applied across SDLC stages; proposes a research agenda toward “SE 2.0”. [3]
- **Vision papers on multi-agent software development**: argue that multiple GPT agents can address tasks beyond coding (planning, requirements, design). [4]

This body of work is valuable, but it tends to be **non-disruptive**: it optimizes the pipeline rather than questioning whether the pipeline remains the right abstraction.

---

## 3. Why the SDLC exists (the “constraint-driven” view)

The SDLC is not only a process model; it is an answer to constraints:

- **Scarce expertise**
  - You cannot instantly scale a “knowledgeable team”; you scope work to what your team can understand and maintain.
- **High marginal cost of change**
  - Every additional feature increases delivery time, QA load, operational complexity, and long-term maintenance cost.
- **Risk management**
  - Testing, reviews, deployment gates, and monitoring exist because changes are error-prone and expensive to roll back.
- **Coordination**
  - SDLC also synchronizes humans: alignment, handoffs, shared artifacts, and accountability.

Under these constraints, SDLC is a rational structure for:

- Translating uncertain intent into requirements.
- Constraining scope (MVP/MMP) due to limited capacity.
- Managing risk through staged validation.

---

## 4. The disruptive hypothesis: “constraint removal” changes the unit of software production

### 4.1 Constraint #1: knowledge scaling

If agentic systems make expertise *cheap and on-demand*, the bottleneck may shift from “can we implement it?” to:

- “Should we implement it?”
- “Is it valuable, usable, safe, compliant?”
- “Can users actually adopt it?”

This is aligned with the observation that many agentic AI attempts fail when organizations merely layer agents onto old workflows, instead of redesigning processes to be agent-native. [5]

### 4.2 Constraint #2: the value–feature gap

Software organizations regularly ship features that are not used or useful. If building becomes cheap, the risk is **building even more waste**. The disruption is not “build more” but “build what matters”:

- Discovering value earlier.
- Validating usage continuously.
- Removing low-value complexity aggressively.

---

## 5. Do we still need an SDLC?

### 5.1 Claim

If GenAI agents can:

- Explore solution spaces quickly,
- Implement reliably,
- Continuously validate against real usage,

…then the SDLC may stop being a linear pipeline and become a **continuous control system**.

### 5.2 A candidate replacement abstraction: Peek → Steer → Ship

Instead of SDLC stages, treat software delivery as a loop whose primary user artifact is a working preview.

1. **Peek (minutes to hours)**
   - Users express intent (goals and constraints), not specs.
   - Agents generate 2–4 alternative previews (e.g., clickable UI + simulated data), plus a small “confidence panel” (risks, cost range, exclusions).
2. **Steer (same day)**
   - Users steer by interacting with the preview and giving short feedback (what to keep/remove, what is confusing, what is missing).
   - Agents iterate the preview until users can complete the key job-to-be-done.
3. **Ship (evidence-gated)**
   - Agents implement production changes (code, tests, integration) and move the preview from simulated to real.
   - Promotion is based on evidence (tests, policy checks, canary) rather than phase completion.
4. **Learn (runtime control loop)**
   - Observability measures task success, adoption, regressions, cost.
   - Agents propose and implement improvements (typically PR-first), including removal/simplification of low-value features.

The key shift: from “phases” to **preview-first feedback-controlled outcomes**, minimizing user-facing documentation.

### 5.3 Proactive value discovery (agents propose useful solutions)

In a post-SDLC framing, the system should not only respond to feature requests. It should proactively propose *useful* options:

- Based on observed workflows and bottlenecks, suggest automation and simplification candidates.
- Surface alternative approaches users might not know to ask for.
- Quantify trade-offs (time-to-value, operational cost, adoption risk) so “building more” does not turn into building waste.

---

## 6. What happens to today’s building blocks?

This section answers your concrete prompt: *tools, language, testing, deployment, operations, monitoring*.

### 6.1 Languages: do we still care which language is used?

**Disruptive question**: If AI can write/translate/maintain any language, should we standardize on the most robust languages (e.g., memory-safe languages) and stop optimizing for human familiarity?

Counterpoint: Language still matters for:

- **Runtime constraints** (latency, footprint).
- **Safety guarantees** (e.g., memory safety properties).
- **Ecosystem/runtime tooling**.
- **Auditability and compliance**.

But the decision criteria may change from “can we hire for it?” to “is it objectively safer/cheaper to operate?”

Related concept work differentiates simpler “AI agents” from broader “agentic AI systems” and emphasizes toolchains, orchestration, and operational characteristics. [6]

### 6.2 Toolchains (IDEs, VCS, tickets): do we still need them as-is?

If agents plan and execute multi-step work with tool access (VCS, compilers, debuggers), traditional artifacts may become:

- **Generated exhaust** rather than primary coordination tools.
- Still needed for audit trails and human oversight.

Agentic programming literature explicitly frames agents as systems that plan, execute, and interact with tools like compilers/debuggers/version control. [2]

### 6.3 Testing: from “prove correctness” to “continuous evidence of reliability + value”

Testing doesn’t go away; it changes:

- More tests can be autogenerated.
- The hard part becomes **evaluation**: what counts as “good enough” in real environments?

Empirically, even today’s AI assistance can have non-obvious productivity effects depending on task and context; rigorous measurement is required. (Example: METR’s study on experienced open-source developers reports mixed results and emphasizes realistic evaluation.) [7]

### 6.4 Deployment: from gated releases to safe continuous change

If generation is continuous, then deployment must become:

- Highly automated,
- Strongly sandboxed,
- Rollback-friendly,
- Policy-governed.

This aligns with the idea that success comes from **redesigning end-to-end processes** and building orchestration/management layers for “digital workers,” rather than just inserting agents into old steps. [5]

### 6.5 Operations/Monitoring (“exploitation”): from observability to autonomous diagnosis and response

When change is continuous, monitoring becomes the control plane:

- Detect regressions in:
  - performance,
  - errors,
  - security,
  - cost,
  - user task success.
- Trigger agentic remediation workflows.

The disruptive view: “ops” is no longer downstream of dev; it is part of the same continuous loop that decides what changes should exist at all.

---

## 7. New constraints replace old constraints

If implementation becomes cheap, the bottleneck shifts to:

- **Governance and safety**
  - tool permissions, blast radius, policy, review.
- **Value validation**
  - what users actually adopt.
- **System coherence**
  - avoiding “AI-generated complexity bloat.”
- **Accountability**
  - who is responsible for autonomous actions?

This is why “agent-native” redesign discussions emphasize orchestration, management approaches, and end-to-end redesign rather than step-level automation. [5]

---

## 8. A research agenda (disruptive questions)

These questions are designed to be researchable (measurable) rather than philosophical.

### 8.1 Post-SDLC structure

- When does a staged SDLC outperform a continuous intent-to-value loop?
- What governance controls are minimally sufficient for safe autonomous change?

### 8.2 Language/stack strategy

- If AI reduces the cost of polyglot stacks, does architectural heterogeneity increase or decrease?
- Under what conditions should organizations standardize on “safer” languages?

### 8.3 Value-feature gap

- Can agentic systems predict *feature adoption* and *task success* before building?
- Can systems automatically remove low-value complexity without harming trust?

### 8.4 Evaluation and measurement

- What benchmark/task suites reflect real software work (context, multi-step, tool use)?
- How do we measure net productivity impact and error rates in realistic settings? [7]

---

## 9. Practical next step: a minimal experiment design

A low-risk experiment to validate the hypothesis:

1. Pick a narrow domain workflow (1–2 user jobs-to-be-done).
2. Implement a **peek → steer → ship** flow (preview-first, then evidence-gated production).
3. Define success metrics:
   - time-to-first-peek,
   - user task success rate,
   - feature adoption,
   - time-to-value,
   - incident rate,
   - cost.
4. Run A/B:
   - Traditional SDLC delivery vs. agentic intent-to-value loop.

---

## References (real sources)

[1] Amalfitano et al. “A Research Roadmap for Augmenting Software Engineering Processes and Software Products with Generative AI.” arXiv:2510.26275. https://arxiv.org/abs/2510.26275

[2] Wang et al. “AI Agentic Programming: A Survey of Techniques, Challenges, and Opportunities.” arXiv:2508.11126. https://arxiv.org/abs/2508.11126

[3] “LLM-Based Multi-Agent Systems for Software Engineering: Literature Review, Vision and the Road Ahead.” arXiv:2404.04834. https://arxiv.org/abs/2404.04834

[4] Rasheed et al. “Autonomous Agents in Software Development: A Vision Paper.” arXiv:2311.18440. https://arxiv.org/abs/2311.18440

[5] Deloitte Insights. “The agentic reality check: Preparing for a silicon-based workforce.” (Tech Trends 2026). https://www.deloitte.com/us/en/insights/topics/technology-management/tech-trends/2026/agentic-ai-strategy.html

[6] “AI Agents vs. Agentic AI: A Conceptual Taxonomy, Applications and Challenges.” arXiv:2505.10468. https://arxiv.org/abs/2505.10468

[7] METR. “Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity.” (Blog + paper link). https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/

[8] Pothukuchi, Kota, Mallikarjunaradhya. “Impact of Generative AI on the Software Development Lifecycle (SDLC).” SSRN 4536700. https://ssrn.com/abstract=4536700

[9] Pereira et al. “Towards AI Agents Supported Research Problem Formulation.” arXiv:2512.12719. https://arxiv.org/abs/2512.12719
