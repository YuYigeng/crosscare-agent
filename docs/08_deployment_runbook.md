# 香港云服务器部署手册

## 资源

- Ubuntu 22.04 LTS，4核8GB，80GB SSD。
- 公网IPv4和一个域名；DNS A记录指向服务器。
- 预算目标：六周服务器、域名和模型API合计不超过500元。

## 部署步骤

1. 创建非root用户并添加SSH公钥。
2. 安装Docker Engine和Compose插件。
3. 克隆仓库，复制 `.env.example` 为 `.env`。
4. 修改 `POSTGRES_PASSWORD`、`CROSSCARE_API_KEY`、`DOMAIN`。
5. 执行 `docker compose up -d --build`。
6. 检查 `https://域名/health` 和 `/docs`。
7. 在 Dify 中配置百炼 `qwen-plus`、`text-embedding-v4` 和 CrossCare API Key；订单级工具还需传入身份节点产生的匿名客户上下文。
8. 导入 DSL，上传 `data/policies/` 到知识库，绑定环境变量。

## 安全与回滚

- 防火墙仅开放22、80、443；数据库不映射公网端口。
- 禁止提交 `.env`，API密钥只保存在环境变量。
- 不把生产 API Key 写入浏览器原型；公网体验使用低权限演示会话并设置限流。
- 单机内存限流仅用于 Demo；生产多实例应在网关或 Redis 实现统一配额。
- 上线前保存云盘快照和数据库备份。
- 回滚：恢复上一镜像标签和数据库快照，再执行 `docker compose up -d`。
