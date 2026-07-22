# Agent failure analysis

These are executable security and reliability scenarios, not production claims.

## 1. Customer identity supplied by the prompt

**Failure:** a user asks the model to set another `customer_id` and read that order.

**Control:** customer identity is injected into the MCP process by the trusted host and is absent from all five tool schemas. The API independently compares that identity with order ownership. `tests/test_mcp_client.py` verifies the cross-customer request returns `403`.

## 2. Model creates a ticket without confirmation

**Failure:** the model calls a side-effecting tool immediately after interpreting a request.

**Control:** `/tickets` requires a short-lived HMAC approval token issued by `/approvals/tickets`, which is deliberately not exposed as an MCP tool. The token binds customer identity and the complete ticket draft. Missing approval returns `428`; a changed draft or customer returns `403`.

## 3. Tool retry creates duplicate tickets

**Failure:** a timeout makes the agent retry after the first write succeeded.

**Control:** every ticket write requires an `Idempotency-Key`; the database returns the original ticket for repeated keys. The response exposes `created: false` on a replay, and the audit outcome is `deduplicated`.

## Claim boundary

The repository currently publishes deterministic tests and offline replay separately from model-backed evaluation. A model result may only be added with provider/model, date, dataset hash, raw traces, latency and token accounting. No local replay metric is labeled as an LLM result.
