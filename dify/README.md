# Dify 配置说明

`crosscare_workflow.yml` 依据 Dify 官方仓库样例编写，文件中的 `version: 0.6.0` 是 DSL 导出结构版本，不代表已安装 Dify 产品的版本号。该文件是待实例验证的安全基线，不应表述为“完整联调工作流”。

## 导入后配置

1. 安装并配置通义千问模型插件，选择 `qwen-plus`。
2. 创建知识库并上传 `data/policies/return_policy.md` 与 `customer_service_sop.md`。
3. 配置 `CROSSCARE_API_BASE` 和 `CROSSCARE_API_KEY` 环境变量。
4. 参照 `workflow_blueprint.yaml` 添加 HTTP Request、Knowledge Retrieval、If/Else 和 Human Input 节点。
5. 每个 HTTP 节点设置服务端 `X-API-Key`，订单级调用同时传入由身份校验节点产生的 `X-Customer-Id`；两者都不能来自用户自由文本。
6. 从 Dify 重新导出完整 DSL，替换当前安全基线文件，并记录 Dify、插件和模型版本。

## 为什么没有伪造“已联调完整DSL”

完整导出依赖实际 Dify 实例、模型插件、知识库ID和用户的云端密钥。当前仓库提供可导入基线、完整蓝图和业务API；获得实例与密钥后再完成最终绑定，避免提交无法验证的假导出文件。

参考结构：<https://github.com/langgenius/dify/tree/main/cli/test/e2e/fixtures/apps>
