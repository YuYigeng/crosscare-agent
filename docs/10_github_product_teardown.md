# GitHub 产品选型与 Dify 拆解

## 评分结论

权重：JD覆盖30%、企业完整性20%、复现20%、评测15%、小白友好10%、活跃与许可5%。Dify 得分最高，作为主底座；Chatwoot 只参考客服流程，Langfuse只参考可观测性。

## Dify 产品定位

Dify 是面向生产级 AI 应用的编排平台，将模型、Prompt、RAG、Agent、工作流、API 和监控放在同一产品中。它的核心用户是 AI 应用产品、开发者、解决方案团队和需要私有部署的企业。

## 信息架构

- Studio：应用、工作流和Agent编排。
- Knowledge：文档处理、索引和检索。
- Tools/Plugins：模型、工具、数据源和触发器。
- Monitoring：日志、Token、用户和效果分析。
- API：把工作流嵌入现有业务系统。

## 为什么适合本作品集

- 可以让代码小白完成大部分编排，同时保留真实 API 和数据库协同。
- 同时覆盖深圳JD高频的 RAG、Agent、工作流、模型接入、监控和私有化部署。
- 支持从原型走向业务 API，不必把整个产品写成一次性 Demo。

## 不足与规避

- 仅部署 Dify 缺少业务差异化：本项目增加订单服务、规则、审计和审批。
- 社区版企业权限能力有限：Demo只设置单工作区，不声称完成复杂RBAC。
- DSL和插件版本变化快：固定版本并保留导出文件与配置说明。
- LLM评测不能只看“感觉不错”：使用固定1,000条测试集做版本对比。

来源：

- <https://github.com/langgenius/dify>
- <https://github.com/labring/FastGPT>
- <https://github.com/infiniflow/ragflow>
- <https://github.com/1Panel-dev/MaxKB>
- <https://github.com/chatwoot/chatwoot>

