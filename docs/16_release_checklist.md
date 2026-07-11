# GitHub 与云端发布清单

## 一、本地发布前检查

```bash
source .venv/bin/activate
pytest
python scripts/preflight.py --profile local
python -m app.seed
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

验收 `/health`、`/docs` 和 `/demo/`，并依次执行订单查询、退款资格判断、人工工单。

## 二、GitHub 发布

公开仓库已于 2026-07-11 发布：`https://github.com/YuYigeng/crosscare-agent`。当前使用仓库级读写部署密钥，通过 GitHub SSH 443 端口推送；以下命令保留为重建参考：

```bash
git init
git add .
git status
git commit -m "feat: publish CrossCare Agent portfolio"
git branch -M main
git remote add origin ssh://git@ssh.github.com:443/YuYigeng/crosscare-agent.git
GIT_SSH_COMMAND="ssh -i ~/.ssh/crosscare_agent_deploy_key -o IdentitiesOnly=yes" git push -u origin main
```

发布前必须人工检查：

- `.env`、数据库、原始下载数据、缓存和密钥均未进入暂存区。
- README 明确说明公开数据模拟，不声称真实客户或生产指标。
- PPT、工作簿、Dify DSL、评测结果和部署说明可从仓库访问。
- 执行 `python scripts/preflight.py --profile github` 检查本地 GitHub 环境。

## 三、云服务器发布

1. 购买香港区域 Ubuntu 服务器并将域名 A 记录指向公网 IP。
2. 安装 Docker Engine 与 Compose 插件，克隆 GitHub 仓库。
3. 复制 `.env.example` 为 `.env`，生成新的数据库密码和 API Key，禁止沿用演示值。
4. 执行 `python scripts/preflight.py --profile cloud`，全部通过后运行 `docker compose up -d --build`。
5. 验证 HTTPS、限流、审计、数据库备份和回滚，再绑定 Dify 工具。

安全密钥示例：

```bash
openssl rand -base64 32
```

## 四、Dify 与百炼联调

- 在百炼创建独立项目密钥并设置预算告警。
- 在 Dify 配置 `qwen-plus` 与 `text-embedding-v4`，密钥只存环境变量或凭证管理器。
- 导入 `dify/crosscare_workflow.yml`，再按 `dify/workflow_blueprint.yaml` 绑定知识库、HTTP 工具和审批节点。
- 用 20 条冒烟样本验证后再执行 1,000 条三版回放；不达门槛时禁止公开宣称验收通过。

## 五、七天回放与用户测试

- 每日固定运行同一测试集，记录成功率、P95、Token、成本、转人工率和失败类型。
- 邀请五名普通体验者完成订单、物流、破损、越权和人工转接任务。
- 只报告交互可用性结果，不把普通体验者描述为行业客户。
