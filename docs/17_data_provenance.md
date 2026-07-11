# 数据来源、许可与使用边界

本项目同时包含代码、虚构政策和多个公开数据源的派生文件，不能用一个统一许可证概括全部内容。

## Olist 派生订单

- 来源：[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)。
- 原始数据约 10 万订单，Kaggle 页面标注许可证为 `CC BY-NC-SA 4.0`。
- 本仓库的 `data/processed/orders_sample.json` 是经过字段裁剪、标识哈希和日期平移的 500 条派生样本。
- 该样本仅用于非商业求职演示与研究；需要保留来源署名，并按原许可证处理派生数据。
- 真实商业或生产项目必须替换为企业自有、已授权或许可兼容的数据。

## Bitext 派生语料

- 来源：[Bitext Retail eCommerce LLM Chatbot Training Dataset](https://huggingface.co/datasets/bitext/Bitext-retail-ecommerce-llm-chatbot-training-dataset)。
- 官方数据卡标注 `CDLA-Sharing-1.0`，共 44,884 条、46 个意图和 13 个类别。
- `data/processed/bitext_eval_600.csv` 与评测集中的 600 条意图样本属于派生数据，应保留来源和相同/兼容的数据许可说明。
- 数据包含合成口语、噪声和少量冒犯性表达，只用于鲁棒性评测，不代表产品回复风格。

## Amazon Reviews’23

- 当前仓库仅提供准备脚本，没有下载、提交或使用 Amazon Reviews’23 的 50,000 条数据。
- 在实际加入仓库前必须再次核对数据条款、允许用途和再分发条件；未完成前不得在简历中写成“已使用”。

## 本地生成材料

- `data/policies/` 是虚构品牌的模拟制度，不代表真实企业。
- 中英噪声和安全越权案例由本项目本地生成。
- JD 数据是公开列表页的定向求职样本，不是官方市场数据，也不是完整职位详情档案。

## 发布要求

1. README 与作品集保留公开数据模拟声明。
2. 发布包必须包含本文件。
3. 不提交原始下载文件、真实个人信息或企业内部数据。
4. 若未来为仓库代码选择开源许可证，需要单独处理，不得覆盖第三方数据自身许可证。
