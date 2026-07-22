# CrossCare Agent

CrossCare 是一个面向 AI 应用开发作品集的企业售后 Agent：Hermes 通过 MCP 编排订单、物流、退款资格和工单工具，FastAPI 负责身份隔离、确定性规则、人工审批、幂等与审计。

> 公开数据模拟项目；不连接真实支付，不执行真实退款，不保存真实个人信息，也不把离线规则结果包装成生产模型指标。

## 30 秒看懂

- **Agent Runtime：** Hermes Agent，负责意图理解与工具编排。
- **工具边界：** 5 个 MCP 工具；模型不能直接访问数据库。
- **身份边界：** `customer_id` 由可信宿主注入，不出现在工具参数中。
- **副作用控制：** 创建工单需要 MCP 外部签发的短期审批令牌，并使用幂等键防止重复写入。
- **可观测性：** 每次工具调用生成 `trace_id`，关联业务 API 的 `request_id`，记录延迟、结果和脱敏参数。
- **验证：** 固定 1,000 条离线数据集、API/MCP 回归测试和独立的模型评测边界。

## 架构

```mermaid
flowchart LR
    U[User] --> H[Hermes Agent]
    H --> M[CrossCare MCP Server]
    M --> A[FastAPI Business API]
    A --> I[Customer isolation]
    A --> R[Refund rules]
    A --> P[Approval and idempotency]
    A --> D[(SQLite or PostgreSQL)]
    M --> T[JSONL traces]
    A --> L[Audit logs]
```

Hermes 只获得以下工具：

| Tool | Side effect | Control |
|---|---:|---|
| `get_order` | No | Host-injected customer context |
| `get_shipment` | No | Ownership check |
| `check_refund_eligibility` | No | Deterministic policy engine; never refunds |
| `create_support_ticket` | Yes | External approval token + idempotency key |
| `get_service_metrics` | No | Aggregate data only |

## 本地运行

要求 Python 3.11+；推荐 `uv`。

```bash
uv venv --python 3.12
uv pip install --python .venv/bin/python -e '.[dev]'
.venv/bin/python -m app.seed
.venv/bin/uvicorn app.main:app --reload
```

或者一条命令启动业务 API：

```bash
docker compose -f docker-compose.local.yml up --build
```

打开 `http://127.0.0.1:8000/demo/` 或 `http://127.0.0.1:8000/docs`。

## 接入 Hermes

1. 启动 CrossCare API。
2. 将 `hermes/config.yaml.example` 中的 `crosscare` 配置合并到 `~/.hermes/config.yaml`。
3. 把示例中的 Python、Trace 路径改成仓库绝对路径。
4. 启动 `hermes`，检查 MCP 工具后进行对话。

可信宿主通过 `CROSSCARE_CUSTOMER_ID` 注入客户身份。该字段不是 MCP tool argument，因此 Prompt 无法把它替换成其他客户。

人工审批通过 API 完成，审批接口不会暴露给模型：

```bash
curl -X POST http://127.0.0.1:8000/approvals/tickets \
  -H 'X-API-Key: demo-crosscare-key' \
  -H 'X-Customer-Id: cus_4c4bc3199633' \
  -H 'Content-Type: application/json' \
  -d '{"order_id":"CC-000001","category":"damaged_delivery","summary":"Package arrived damaged and requires human review.","priority":"high","requires_approval":true}'
```

## 测试与评测

```bash
.venv/bin/pytest
.venv/bin/python scripts/run_replay.py \
  --dataset data/processed/evaluation_1000.jsonl \
  --mode agent \
  --output outputs/replay_agent.json
```

评测结果分为两类：

- `scripts/run_replay.py`：确定性离线回放，只验证标签、路由与安全规则，不代表 LLM 表现。
- 模型评测：只有在记录 provider、model、日期、数据集 hash、原始 trace、Token 和延迟后才允许发布。目前仓库不声明未经运行的模型指标。

三个可执行失败场景和控制措施见 [Agent failure analysis](docs/agent_failure_analysis.md)。

## 安全边界

- API Key 只认证调用方，订单级授权仍要求可信客户上下文。
- 客户上下文不由模型提供。
- 退款工具只返回资格判断，永不执行支付动作。
- 工单创建要求短期 HMAC 审批令牌；令牌绑定客户和完整工单草稿。
- 幂等键阻止工具超时重试产生重复工单。
- Trace 对客户标识做 hash，且不记录审批令牌。
- Prompt、工具说明和规则引擎不是强安全边界；业务 API 才是最终执行边界。

## 关键技术决策

1. **Hermes 在业务服务之外。** Agent 可以变化，权限和业务规则必须保持确定性。
2. **MCP 而不是修改 Hermes Core。** 企业工具作为独立边缘能力接入，避免扩大 Agent 核心工具面。
3. **检索与动作分离。** 查询可以自动执行，有副作用的动作需要显式审批。
4. **评测声明分层。** 离线规则结果、真实模型结果和生产指标不可混用。

## 已知限制

- 使用公开模拟数据，不证明真实客户收益或生产可用性。
- 本地默认 SQLite；PostgreSQL Compose 用于部署演示。
- 当前没有公网 Demo；推荐本地 Docker 和录屏演示。
- 模型评测需要使用者提供兼容 API，并单独保存可复现实验元数据。

## 核心文档

- [Architecture and API](docs/03_architecture_and_api.md)
- [Evaluation plan](docs/04_evaluation_plan.md)
- [Deployment runbook](docs/08_deployment_runbook.md)
- [Data provenance](docs/17_data_provenance.md)
- [Failure analysis](docs/agent_failure_analysis.md)
- [Demo and interview guide](docs/demo_and_interview_guide.md)

## AI-assisted development disclosure

Codex 用于实现与测试辅助；问题定义、架构取舍、权限边界、代码审查和验收由仓库维护者负责。上游数据及许可证边界见 `DATA_LICENSES.md`。
