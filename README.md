# CrossCare Agent

CrossCare Agent 是一个面向 AI 产品经理求职作品集的企业级模拟项目：基于公开电商数据，演示跨境售后场景中的订单查询、物流追踪、退款资格判断、工单创建、人工审批和审计追踪。

公开仓库：<https://github.com/YuYigeng/crosscare-agent>

> 本项目是基于公开数据的模拟项目，不代表真实客户、真实收入或生产上线结果；不连接真实支付，不执行真实退款，不保存真实个人信息。

## 为什么这个项目值得拆解

它把常见的“知识库聊天机器人”推进到可解释的业务动作：

1. 订单、商品、物流是结构化业务数据。
2. 目标方案由 RAG 提供售后政策依据；当前已完成政策材料与工作流骨架，真实知识库尚待 Dify 实例联调。
3. 规则引擎约束金额、时限和高风险原因。
4. 低置信度、越权和金额风险进入人工审批。
5. 每次查询和动作都保留 `request_id`、证据和审计日志。

## 已交付内容

- `app/`：FastAPI、SQLAlchemy、规则引擎和审计逻辑。
- `data/processed/`：500 笔 Olist 脱敏订单、600 条 Bitext 评测样本、1,000 条固定测试集。
- `dify/`：待实例验证的 Dify 安全基线 DSL、目标蓝图与配置说明。
- `docs/`：立项、BRD、PRD、架构、评测、交付和面试材料。
- `research/`：50 条深圳岗位样本与项目选型依据。
- `deploy/`：PostgreSQL、Caddy、Docker Compose 上云配置。
- `prototype/`：调用同一业务 API 的响应式交互原型。
- `tests/`：核心规则和 API 验收测试。
- `outputs/`：JD 分析工作簿、14 页作品集和离线回放结果。

## 快速运行

要求 Python 3.11+。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
cp .env.example .env
python -m app.seed
uvicorn app.main:app --reload
```

打开：

- API 文档：`http://127.0.0.1:8000/docs`
- 交互原型：`http://127.0.0.1:8000/demo/`
- 健康检查：`http://127.0.0.1:8000/health`
- 业务接口请求头：`X-API-Key: demo-crosscare-key`
- 订单级接口还要求匿名客户上下文：`X-Customer-Id: cus_4c4bc3199633`

示例：

```bash
curl -H 'X-API-Key: demo-crosscare-key' \
  -H 'X-Customer-Id: cus_4c4bc3199633' \
  http://127.0.0.1:8000/orders/CC-000001
```

## 数据复现

```bash
python scripts/prepare_olist.py \
  --zip /path/to/archive.zip \
  --output data/processed/orders_sample.json \
  --stats data/processed/olist_stats.json \
  --limit 500

python scripts/prepare_bitext.py --limit 600
python scripts/build_evaluation_set.py
python scripts/run_replay.py --dataset data/processed/evaluation_1000.jsonl --mode agent
```

数据来源：

- Olist：<https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce>
- Bitext：<https://huggingface.co/datasets/bitext/Bitext-retail-ecommerce-llm-chatbot-training-dataset>
- Amazon Reviews'23：<https://amazon-reviews-2023.github.io/main.html>

Bitext 派生样本遵循 CDLA-Sharing 1.0；仓库不提交 Olist 原始压缩包或 Amazon 全量数据。

Olist 派生订单受 `CC BY-NC-SA 4.0` 约束；各文件的来源、许可和再分发边界见 `docs/17_data_provenance.md`。Amazon Reviews’23 当前仅提供准备脚本，尚未进入项目数据或评测结果。

## 云端部署

```bash
cp .env.example .env
# 修改 POSTGRES_PASSWORD、CROSSCARE_API_KEY、DOMAIN
docker compose up -d --build
```

推荐香港区域 Ubuntu 22.04、4 核 8GB、80GB 磁盘。公网发布前必须完成 `docs/08_deployment_runbook.md` 的安全检查。

发布前自动检查：

```bash
python scripts/preflight.py --profile local
python scripts/preflight.py --profile github
python scripts/preflight.py --profile cloud
```

完整发布步骤见 `docs/16_release_checklist.md`。

## 验收边界

- 当前仓库可验证数据处理、业务 API、规则和离线评测框架。
- Dify 模型评测、HTTPS 公网 Demo 和七天在线回放需要用户提供百炼 API Key、云服务器和域名。
- `outputs/replay_*.json` 是本地确定性逻辑结果，不得包装成生产 LLM 指标。
