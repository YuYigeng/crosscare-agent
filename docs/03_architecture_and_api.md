# 架构与接口设计

## 当前已验证架构

```mermaid
flowchart LR
  B[本地交互原型] --> A[CrossCare FastAPI]
  A --> S[(SQLite Demo)]
  A --> R[规则引擎]
  A --> T[工单与审计]
```

当前已完成 FastAPI、SQLite、规则、工单、审计和浏览器交互验证；尚未接入真实模型与知识库。

## 目标联调架构

```mermaid
flowchart LR
  U[用户] --> D[Dify Workflow]
  D --> M[百炼 qwen-plus]
  D --> K[售后政策知识库]
  D --> A[CrossCare FastAPI]
  A --> P[(PostgreSQL)]
  A --> R[规则引擎]
  R --> H[人工审批/工单]
  D --> O[监控与评测]
```

## 数据原则

- Olist 原始客户标识经过 SHA-256 截断处理。
- Demo 日期整体平移到统一参考日，仅保留业务时间关系。
- API 不返回姓名、地址、邮箱和电话。
- 原始大文件进入 `data/raw` 或 `data/downloads`，不提交仓库。

## 公共响应包

```json
{
  "request_id": "req_xxx",
  "confidence": 0.95,
  "evidence": ["orders.status=delivered"],
  "requires_approval": true,
  "result": {}
}
```

## 接口

- `GET /orders/{order_id}`：订单和商品。
- `GET /shipments/{tracking_id}`：物流状态。
- `POST /refunds/eligibility`：资格与审批要求。
- `POST /tickets`：人工工单。
- `POST /feedback`：用户反馈。
- `GET /metrics`：Demo 运营统计。

Swagger/OpenAPI 由 FastAPI 自动生成，业务接口请求头为 `X-API-Key`。

订单、物流、退款资格和订单关联工单还必须携带 `X-Customer-Id`。该字段代表上游身份系统传入的匿名客户上下文，不是浏览器自行填写即可成立的真实身份认证；生产环境必须由 API 网关或登录服务校验后注入。

服务内置单进程内存限流作为 Demo 安全基线。多实例生产环境应改用网关或 Redis 限流，不能把当前实现描述为生产级分布式限流。
