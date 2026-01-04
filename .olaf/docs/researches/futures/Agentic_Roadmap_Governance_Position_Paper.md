# Agentic Roadmap Governance

## Executive summary

Many organizations already have more roadmap work than they can deliver. The usual explanation is “capacity constraints.” This paper proposes a different diagnosis for many large organizations:

- Roadmaps are often **budget- and incentive-shaped** (keep teams funded, keep teams busy, satisfy stakeholders), not strictly value-shaped.
- This produces a recurring pattern: **output-heavy roadmaps** (features shipped) with weak evidence of **outcome impact** (user value, business value).

The disruptive opportunity with GenAI and agentic systems is not to help teams “ship the roadmap faster,” but to **continuously challenge whether the roadmap should exist as written**, using:

- Product telemetry and user outcomes
- Competitive signals and market evidence
- Value-based prioritization and opportunity cost reasoning
- Preview-first experimentation (time-to-first-peek) to replace speculative debates

This document proposes an **agentic governance model** that treats roadmaps as hypotheses and creates an “AI challenge function” to pressure-test items before they consume large budget.

---

## 1. Problem statement

### 1.1 Symptoms in large companies

- Roadmaps are full and stay full.
- Delivery is behind, so the organization asks for:
  - more headcount,
  - bigger budgets,
  - “faster execution,”
  - more process.
- Meanwhile, many shipped items have low adoption, unclear benefit, or create ongoing operational complexity.

### 1.2 Root causes (hypothesis)

In many organizations, the roadmap is not a neutral plan. It is a multi-purpose artifact used for:

- **Funding justification** (maintain budget lines)
- **Utilization** (keep teams busy / avoid idle capacity)
- **Stakeholder management** (promise something to everyone)
- **Narrative stability** (avoid changing commitments)

This creates a structural bias toward **keeping items on the roadmap** once they appear, regardless of new evidence.

---

## 2. Why “more features” is not “more value”

### 2.1 Feature overload and usability trade-offs

Marketing research has shown that adding features can decrease perceived usability and reduce customer satisfaction once products become too complex (“feature fatigue”). This supports the idea that “build more” can become a value-destroying strategy. [FF-2005]

### 2.2 Value-based framing

Classic value-based software engineering argues that many software activities treat all requirements/defects/tests as equally important, but real projects should explicitly prioritize based on value. [VBSE-ACM]

### 2.3 Data-driven reality check

At scale, organizations increasingly use telemetry/event data to understand usage, but doing so creates new tensions across roles and teams. Telemetry is powerful, but turning it into decision-making is a socio-technical challenge. [Bones-ICSE]

---

## 3. What changes with agentic GenAI

### 3.1 From “AI helps us ship faster” to “AI helps us decide better”

A key lesson from enterprise agentic adoption narratives is that value does not come from layering agents on top of old processes, but from **redesigning the end-to-end workflow** to be agent-native. [Deloitte-2026]

### 3.2 From debate-first to preview-first

If agents can generate credible previews quickly, roadmap debate can shift from:

- “Argue about it in a meeting”

to

- “Show a peek, measure reaction, iterate or kill.”

### 3.3 A caution on measurement

Productivity and impact claims about AI can be non-obvious and context dependent; robust evaluation is required rather than assumptions. [METR-2025]

---

## 4. Agentic Roadmap Governance (ARG): the model

ARG adds a standing “challenge function” to the roadmap process.

### 4.1 Key principle

- The roadmap is a **set of hypotheses**.
- Any hypothesis that consumes significant budget must be justified with evidence.
- Evidence should be acquired cheaply through **preview-first experiments**.

### 4.2 Replace “roadmap items” with Bet Cards

A roadmap item becomes a **Bet Card** that must define:

- **User outcome** (task success, time saved, adoption, retention, etc.)
- **Business outcome** (revenue, margin, cost-to-serve, risk reduction)
- **Target users / segment**
- **Evidence level**
- **Expected value range** + confidence
- **Kill criteria** (what evidence would stop the work)

### 4.3 The Agentic Challenge Pack

For each Bet Card, agents generate a short “challenge pack” (ideally 1 screen each, not a document):

1. **Telemetry agent**
   - What do users do today?
   - What are the measurable bottlenecks?
   - Which existing features are unused/underused?

2. **Experiment / preview agent**
   - The fastest “peek” to reduce uncertainty
   - A/B design and measurement plan

3. **Competitive agent**
   - Is this parity or differentiation?
   - What happens if a competitor ships it first?

4. **Economics agent**
   - Build cost (engineering effort)
   - Run cost (cloud, ops)
   - Maintain cost (complexity footprint)
   - Opportunity cost vs other bets

5. **Complexity + risk agent**
   - Security/compliance implications
   - Operational burden
   - Expected failure modes

### 4.4 Decision rule: evidence gates

Instead of “approved because it’s on the roadmap,” an item must pass gates:

- **Gate 1: Time-to-first-peek**
  - Can we show a plausible preview in days (not weeks)?
- **Gate 2: Outcome plausibility**
  - Is there credible evidence the outcome metric can move?
- **Gate 3: Risk acceptability**
  - Are operational/security risks bounded?
- **Gate 4: Portfolio fit**
  - Is this the best use of budget vs alternative bets?

If gates fail, the default action is **kill or re-scope**, not “keep it and hope.”

---

## 5. How this changes the meaning of a roadmap

### 5.1 Roadmap as a learning system

A roadmap becomes a continuously updated set of bets with:

- explicit outcomes
- short feedback cycles
- strong kill mechanisms
- measurable learning velocity

### 5.2 “Keeping teams busy” becomes a visible anti-goal

ARG makes it explicit:

- If the best value action is to **stop building** and simplify/remove, then that is the right move.
- This requires governance that rewards value, not utilization.

---

## 6. Implementation: what to do in 90 days

### Phase 1 (Weeks 1–2): Instrument the decision

- Standardize Bet Card fields.
- Define outcome metrics per product area.
- Define “time-to-first-peek” target.

### Phase 2 (Weeks 3–6): Pilot the challenge pack

- Apply ARG to 10 roadmap items.
- Require preview-first for at least 5.
- Track killed/re-scoped items.

### Phase 3 (Weeks 7–12): Institutionalize gates

- Make evidence gates mandatory for quarter-level funding.
- Publish portfolio dashboard:
  - outcomes vs outputs
  - adoption and usage
  - complexity trend
  - kill rate

---

## 7. Evaluation (how to prove ARG works)

Run a controlled comparison over a quarter:

- **Control**: normal roadmap governance
- **Treatment**: ARG (Bet Cards + Challenge Packs + evidence gates)

Measure:

- time-to-first-peek
- percentage of items killed early
- adoption / task success change per shipped item
- operational incident rate
- net cost avoided (stopped work + reduced maintenance)

---

## 8. Risks and failure modes

- **Garbage in, garbage out**: weak telemetry or wrong metrics will mislead.
- **Politics**: agents can be ignored if incentives reward utilization.
- **Over-automation**: agentic outputs may create false confidence.
- **Privacy/compliance**: competitive analysis and telemetry must respect constraints.

ARG must therefore include:

- human accountability
- audit trails
- conservative autonomy for agents in decision-making

---

## References (real sources)

- [VBSE-ACM] Barry Boehm. “Value-based software engineering.” ACM SIGSOFT Software Engineering Notes (2003). https://dl.acm.org/doi/10.1145/638750.638776
- [FF-2005] Debora Viana Thompson, Rebecca W. Hamilton, Roland T. Rust. “Feature Fatigue: When Product Capabilities Become Too Much of a Good Thing.” Journal of Marketing Research (2005). https://doi.org/10.1509/jmkr.2005.42.4.431
- [Bones-ICSE] Titus Barik, Rob DeLine, et al. “The Bones of the System: A Case Study of Logging and Telemetry at Microsoft.” ICSE (2017). Microsoft Research page (PDF available): https://www.microsoft.com/en-us/research/publication/case-the-bones-of-the-system-a-study-of-logging-and-telemetry-at-microsoft/
- [Deloitte-2026] Deloitte Insights. “The agentic reality check: Preparing for a silicon-based workforce.” Tech Trends 2026. https://www.deloitte.com/us/en/insights/topics/technology-management/tech-trends/2026/agentic-ai-strategy.html
- [METR-2025] METR. “Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity.” https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/
- [Cagan-2015] Marty Cagan. “The Alternative to Roadmaps.” SVPG (2015). https://www.svpg.com/the-alternative-to-roadmaps/

---

*Draft saved: January 3, 2026*
