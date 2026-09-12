# Learning Progress

**Topic:** AI guardrails (Защитные механизмы ИИ)
**Goal:** Understand production guardrails
**Level:** Intermediate
**Deadline:**

## Blocks
| # | Block | Status | Last Review | Next Review |
|---|-------|--------|-------------|-------------|
| 1 | Threat modeling and pre-execution tool guardrails | 🟢 mastered | 2026-09-11 | 2026-09-12 |
| 2 | Tool permissions and least privilege | 🟢 mastered | 2026-09-11 | 2026-09-12 |
| 3 | Fail-open, fail-closed, and human escalation | 🟢 mastered | 2026-09-11 | 2026-09-12 |
| 4 | Monitoring and privacy-safe logging | 🟢 mastered | 2026-09-11 | 2026-09-12 |
| 5 | Evals, false positives, and false negatives | 🟢 mastered | 2026-09-11 | 2026-09-12 |
| 6 | Human escalation and reviewer decisions | 🟢 mastered | 2026-09-11 | 2026-09-12 |

## Weak Areas (need to revisit)
- Distinguish `or` from `and` when defining approval policies.

## Session Notes
- Identified assets, attack paths, impact, and controls for AI-assisted money transfers.
- Applied an approval rule for high-value transfers or new recipients.
- Applied action and scope constraints to an order-cancellation request.
- Chose failure policies according to operation impact and reversibility.
- Defined privacy-safe audit fields and a prompt-injection alert threshold.
- Used evaluation scenarios to detect guardrail regressions before production.
- Distinguished automatic blocking from escalation for manual decisions or incident investigation.
- Completed the production guardrails section; review all blocks on 2026-09-12, 2026-09-14, and 2026-09-18.
- Completed Grounding review on 2026-09-12: input and output grounding, source selection, claim validation, source attribution, confidence scoring, and grounding beyond RAG.
- Weak area for Grounding review: resolving conflicting sources by checking authority, freshness, and whether an API field is explicitly authoritative for the requested operation.
- Review Grounding on 2026-09-13, 2026-09-15, and 2026-09-19.