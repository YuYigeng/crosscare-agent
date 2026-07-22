# Demo and interview guide

## 3–5 minute demo

1. Show the architecture: Hermes → MCP → FastAPI → policy/database.
2. Ask for order `CC-000001`; point out the MCP schema has no `customer_id` argument.
3. Ask for shipment status and refund eligibility; show `trace_id`, API `request_id`, evidence, and `simulated_action_only`.
4. Ask Hermes to create a ticket without approval; show the `428` denial.
5. Approve the exact draft through `/approvals/tickets`, then create it through MCP.
6. Repeat with the same idempotency key; show the same ticket and `created: false`.
7. Change `CROSSCARE_CUSTOMER_ID` to an unauthorized customer and show order lookup returns `403`.

Do not show or narrate real secrets. Use the committed demo API key only for the local simulation.

## Five-minute project story

**Problem:** a normal chatbot can answer policy questions but cannot safely perform customer-specific actions.

**Design:** Hermes handles language and tool selection. A standalone MCP adapter exposes five narrow tools. FastAPI remains the execution boundary for identity, policy, approval, idempotency, and audit.

**Hard parts:** preventing the model from choosing customer identity, ensuring side effects require confirmation, and making retries safe.

**Evidence:** API/MCP tests, a fixed 1,000-case offline dataset, structured traces, a clean Docker build, and explicit separation between deterministic replay and model-backed evaluation.

**Limit:** this is a public-data simulation and does not claim production traffic, real refunds, or unrun model metrics.

## Twenty-minute deep dive

1. Threat model and why Prompt instructions are not authorization.
2. MCP tool schemas and trusted customer-context injection.
3. Refund rule engine and the boundary between model confidence and deterministic policy.
4. Short-lived approval token: signed fields, expiry, and draft/customer binding.
5. Idempotency behavior when an Agent retries after an uncertain timeout.
6. Trace-to-audit correlation and sensitive-field redaction.
7. Test pyramid: pure rules, API integration, MCP adapter, Docker smoke test, optional model evaluation.
8. Next production steps: OIDC identity propagation, durable approval store, migrations, distributed rate limiting, and OpenTelemetry.

## Likely interview questions

### Why Hermes instead of a deterministic workflow?

Hermes is useful for open-ended language interpretation and multi-tool selection. Deterministic code still owns authorization and business decisions. Stable flows can bypass the Agent and call the same API directly.

### Why can’t the model pass `customer_id`?

Any model-visible argument is attacker-influenced. The host binds customer identity to the MCP process, and the API validates ownership again.

### Why is approval outside MCP?

If the model can mint its own approval, confirmation is cosmetic. The approval endpoint is intentionally absent from the MCP tool list and signs the exact ticket draft and customer.

### How do you prevent duplicate actions?

The caller supplies an idempotency key. The database stores it uniquely and returns the existing ticket on replay, so a timeout retry does not create a second write.

### How do you know a Skill or prompt change is better?

Run a frozen regression set, compare tool selection, parameter validity, security denials, latency, and tokens, then inspect regressions. Deterministic replay and LLM results are reported separately.

### Was this built with Codex?

Codex assisted implementation and tests. I defined the problem, selected the boundaries, reviewed the changes, reproduced failures, ran the acceptance checks, and can explain or modify every critical path.
