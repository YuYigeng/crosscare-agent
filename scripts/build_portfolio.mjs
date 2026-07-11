import fs from "node:fs/promises";
import path from "node:path";
import {
  Presentation,
  PresentationFile,
  layers,
  shape,
  table,
  text,
} from "@oai/artifact-tool";

const projectRoot = process.env.PROJECT_ROOT || process.cwd();
const scratchDir = process.env.SCRATCH_DIR || path.join(projectRoot, "outputs", "portfolio-preview");
const finalPptx = path.join(projectRoot, "outputs", "CrossCare_AI_PM_Portfolio.pptx");
const presentation = Presentation.create({ slideSize: { width: 1280, height: 720 } });

const COLORS = {
  ink: "#111111",
  muted: "#5F6A70",
  panel: "#F2F2F2",
  rule: "#B8BCC4",
  accent: "#6DCBF4",
  accentStrong: "#3D8DFF",
  warning: "#FFF3D6",
  safe: "#E5F4EA",
  danger: "#FBE5E5",
  white: "#FFFFFF",
};

function txt(value, options = {}) {
  return text([value], {
    position: options.position,
    width: options.width,
    height: options.height,
    name: options.name,
    style: {
      fontSize: options.fontSize || "24px",
      typeface: "Helvetica Neue",
      color: options.color || COLORS.ink,
      bold: options.bold || false,
      alignment: options.alignment || "left",
      verticalAlignment: options.verticalAlignment || "top",
      autoFit: options.autoFit || "shrinkText",
      insets: options.insets || { top: 0, right: 0, bottom: 0, left: 0 },
    },
  });
}

function panel(left, top, width, height, fill = COLORS.panel, radius = "roundRect") {
  return shape({
    geometry: radius,
    fill,
    line: { style: "solid", width: 0, fill },
    position: { left, top },
    width,
    height,
  });
}

function addFooter(slide, slideNumber, source = "") {
  slide.compose(
    layers({ width: "fill", height: "fill" }, [
      txt(source, {
        position: { left: 42, top: 665 },
        width: 1050,
        height: 24,
        fontSize: "10px",
        color: COLORS.muted,
        verticalAlignment: "bottom",
      }),
      txt(String(slideNumber), {
        position: { left: 1184, top: 660 },
        width: 54,
        height: 24,
        fontSize: "13px",
        alignment: "right",
        verticalAlignment: "bottom",
      }),
    ]),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
}

function baseSlide(title, slideNumber, source = "") {
  const slide = presentation.slides.add();
  slide.background.fill = COLORS.white;
  slide.compose(
    layers({ width: "fill", height: "fill" }, [
      txt(title, {
        position: { left: 42, top: 34 },
        width: 1196,
        height: 84,
        fontSize: "39px",
        bold: true,
        autoFit: "shrinkText",
      }),
    ]),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
  addFooter(slide, slideNumber, source);
  return slide;
}

// 1 — Cover, adapted from Codex Grid slide 01.
{
  const slide = presentation.slides.add();
  slide.background.fill = COLORS.white;
  slide.compose(
    layers({ width: "fill", height: "fill" }, [
      txt("AI PRODUCT PORTFOLIO", {
        position: { left: 42, top: 42 }, width: 600, height: 46, fontSize: "20px", bold: true, color: COLORS.accentStrong,
      }),
      txt("CrossCare Agent", {
        position: { left: 42, top: 170 }, width: 1020, height: 160, fontSize: "78px", bold: true, verticalAlignment: "bottom",
      }),
      txt("跨境电商售后异常处置智能体", {
        position: { left: 42, top: 338 }, width: 1000, height: 82, fontSize: "38px", color: COLORS.muted,
      }),
      panel(42, 510, 1196, 110, "#EAF5F7"),
      txt("公开数据模拟｜Dify + FastAPI + RAG + 规则 + 人工审批｜深圳企业 AI 应用产品经理作品集", {
        position: { left: 72, top: 540 }, width: 1128, height: 50, fontSize: "24px", verticalAlignment: "middle",
      }),
    ]),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
}

// 2 — Comparison.
{
  const slide = baseSlide("真正的企业 AI，不止回答问题，还要安全地完成业务动作", 2);
  slide.compose(
    layers({ width: "fill", height: "fill" }, [
      txt("用户问：这笔订单为什么还没到？现在能不能退款？", {
        position: { left: 42, top: 126 }, width: 1196, height: 62, fontSize: "28px", color: COLORS.muted,
      }),
      panel(42, 235, 570, 300, COLORS.panel),
      panel(668, 235, 570, 300, "#EAF5F7"),
      txt("普通知识库机器人", { position: { left: 74, top: 270 }, width: 500, height: 50, fontSize: "31px", bold: true }),
      txt("• 复述退款政策\n• 不知道订单真实状态\n• 容易把“符合条件”说成“退款完成”\n• 无法留下业务审计", {
        position: { left: 74, top: 338 }, width: 500, height: 150, fontSize: "23px", color: COLORS.muted,
      }),
      txt("CrossCare 目标方案", { position: { left: 700, top: 270 }, width: 500, height: 50, fontSize: "31px", bold: true, color: COLORS.accentStrong }),
      txt("• 调订单与物流 API\n• 用 RAG 提供政策依据\n• 用规则控制金额与时限\n• 高风险转人工并记录审计", {
        position: { left: 700, top: 338 }, width: 500, height: 150, fontSize: "23px", color: COLORS.ink,
      }),
      txt("产品机会：把“会聊天”升级成“可执行、可解释、可验收”的企业流程。", {
        position: { left: 42, top: 580 }, width: 1196, height: 52, fontSize: "28px", bold: true,
      }),
    ]),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
}

// 3 — JD evidence, adapted from layout 19.
{
  const slide = baseSlide("50 张深圳岗位列表卡片显示：学历是门槛，证据链是突破口", 3,
    "来源：4个BOSS直聘公开列表页，采集于2026-07-10；非独立详情页，投递前需逐条复核");
  slide.compose(
    layers({ width: "fill", height: "fill" }, [
      txt("目标不是与成熟履历正面对撞，而是在愿意看能力的垂直 SaaS、AI 创业团队和解决方案厂商中，用项目证据换取面试。", {
        position: { left: 42, top: 120 }, width: 1196, height: 100, fontSize: "24px", color: COLORS.muted,
      }),
      panel(42, 285, 374, 310, COLORS.warning),
      panel(453, 285, 374, 310, COLORS.panel),
      panel(864, 285, 374, 310, "#EAF5F7"),
      txt("90%", { position: { left: 74, top: 340 }, width: 300, height: 100, fontSize: "62px", bold: true, verticalAlignment: "bottom" }),
      txt("样本明确要求本科", { position: { left: 74, top: 470 }, width: 300, height: 70, fontSize: "25px" }),
      txt("21K", { position: { left: 485, top: 340 }, width: 300, height: 100, fontSize: "62px", bold: true, verticalAlignment: "bottom" }),
      txt("薪资区间中点中位数", { position: { left: 485, top: 470 }, width: 300, height: 70, fontSize: "25px" }),
      txt("30", { position: { left: 896, top: 340 }, width: 300, height: 100, fontSize: "62px", bold: true, verticalAlignment: "bottom", color: COLORS.accentStrong }),
      txt("与 12–18K 目标有重叠", { position: { left: 896, top: 470 }, width: 300, height: 70, fontSize: "25px" }),
    ]),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
}

// 4 — Competency chart, adapted from layout 20.
{
  const slide = baseSlide("岗位要的是六种能力同时闭环，技术名词只是其中一部分", 4,
    "来源：50张公开列表卡片摘要的定向编码；仅用于求职方向判断");
  slide.charts.add("bar", {
    position: { left: 42, top: 145, width: 600, height: 475 },
    categories: ["业务洞察", "产品基本功", "AI技术理解", "数据评测", "项目交付", "沟通商业化"],
    series: [{ name: "覆盖岗位数", values: [11, 16, 14, 4, 13, 12], fill: COLORS.accentStrong }],
    hasLegend: false,
    dataLabels: { showValue: true, position: "outEnd" },
    xAxis: { majorGridlines: { style: "solid", width: 1, fill: "#EDEDED" }, textStyle: { fontSize: "11px" } },
    yAxis: { textStyle: { fontSize: "13px" } },
    chartFill: COLORS.white,
    chartLine: { style: "solid", width: 0, fill: COLORS.white },
  });
  slide.compose(
    layers({ width: "fill", height: "fill" }, [
      panel(695, 150, 500, 130, COLORS.panel),
      panel(695, 315, 500, 130, "#EAF5F7"),
      panel(695, 480, 500, 130, COLORS.warning),
      txt("产品基本功", { position: { left: 728, top: 180 }, width: 180, height: 36, fontSize: "25px", bold: true }),
      txt("BRD、PRD、用户故事、验收", { position: { left: 728, top: 225 }, width: 430, height: 34, fontSize: "21px", color: COLORS.muted }),
      txt("AI 技术理解", { position: { left: 728, top: 345 }, width: 200, height: 36, fontSize: "25px", bold: true }),
      txt("Dify、RAG、工具、规则、审批", { position: { left: 728, top: 390 }, width: 430, height: 34, fontSize: "21px", color: COLORS.muted }),
      txt("项目交付", { position: { left: 728, top: 510 }, width: 180, height: 36, fontSize: "25px", bold: true }),
      txt("Sprint、RACI、部署、回滚", { position: { left: 728, top: 555 }, width: 430, height: 34, fontSize: "21px", color: COLORS.muted }),
    ]),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
}

// 5 — GitHub selection.
{
  const slide = baseSlide("Dify 不是作品本身，而是最适合承载完整业务闭环的底座", 5,
    "来源：GitHub项目公开README；评分方法见 research/github_selection.csv");
  slide.charts.add("bar", {
    position: { left: 42, top: 150, width: 610, height: 460 },
    categories: ["Dify", "FastGPT", "MaxKB", "RAGFlow", "Chatwoot"],
    series: [{ name: "加权得分", values: [89.3, 84.7, 81.6, 79.1, 73.4], fill: COLORS.accentStrong }],
    hasLegend: false,
    dataLabels: { showValue: true, position: "outEnd" },
    xAxis: { min: 0, max: 100, majorGridlines: { style: "solid", width: 1, fill: "#EDEDED" } },
    chartFill: COLORS.white,
    chartLine: { style: "solid", width: 0, fill: COLORS.white },
  });
  slide.compose(
    layers({ width: "fill", height: "fill" }, [
      panel(700, 160, 490, 130, "#EAF5F7"),
      panel(700, 325, 490, 130, COLORS.panel),
      panel(700, 490, 490, 130, COLORS.warning),
      txt("覆盖最完整", { position: { left: 732, top: 188 }, width: 210, height: 38, fontSize: "26px", bold: true }),
      txt("工作流、RAG、Agent、模型、API、监控", { position: { left: 732, top: 235 }, width: 420, height: 34, fontSize: "20px" }),
      txt("代码小白可复现", { position: { left: 732, top: 353 }, width: 260, height: 38, fontSize: "26px", bold: true }),
      txt("可视化编排，同时保留真实接口协作", { position: { left: 732, top: 400 }, width: 420, height: 34, fontSize: "20px" }),
      txt("必须重新定义业务", { position: { left: 732, top: 518 }, width: 270, height: 38, fontSize: "26px", bold: true }),
      txt("部署 Dify ≠ 完成产品；差异在数据、规则和交付", { position: { left: 732, top: 565 }, width: 420, height: 40, fontSize: "20px" }),
    ]),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
}

// 6 — Users.
{
  const slide = baseSlide("同一条售后链路，三类用户关注的结果完全不同", 6);
  const xs = [42, 453, 864];
  const titles = ["消费者", "一线客服", "客服主管"];
  const bodies = [
    "快速知道订单状态\n明确下一步怎么做\n不被错误承诺误导",
    "少切系统、少复制文案\n获得订单和政策证据\n复杂问题快速转人工",
    "控制金额与越权风险\n看见失败类型与转人工率\n用评测决定是否发布",
  ];
  const accents = [COLORS.panel, "#EAF5F7", COLORS.warning];
  const items = [];
  xs.forEach((left, index) => {
    items.push(panel(left, 190, 374, 390, accents[index]));
    items.push(txt(titles[index], { position: { left: left + 32, top: 235 }, width: 310, height: 50, fontSize: "32px", bold: true }));
    items.push(txt(bodies[index], { position: { left: left + 32, top: 330 }, width: 310, height: 180, fontSize: "24px", color: COLORS.muted }));
  });
  slide.compose(layers({ width: "fill", height: "fill" }, items), { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 });
}

// 7 — Scope and value.
{
  const slide = baseSlide("MVP只做高频售后决策，把真实支付和高风险动作留在边界外", 7);
  slide.compose(
    layers({ width: "fill", height: "fill" }, [
      panel(42, 150, 570, 430, "#EAF5F7"),
      panel(668, 150, 570, 430, COLORS.panel),
      txt("MVP 内", { position: { left: 74, top: 190 }, width: 250, height: 50, fontSize: "31px", bold: true, color: COLORS.accentStrong }),
      txt("• 订单与物流查询\n• 退款资格判断\n• 破损、错发、漏发\n• 中英混合输入\n• 工单、审批、审计", {
        position: { left: 74, top: 270 }, width: 480, height: 230, fontSize: "25px",
      }),
      txt("明确不做", { position: { left: 700, top: 190 }, width: 250, height: 50, fontSize: "31px", bold: true }),
      txt("• 真实支付与退款\n• 真实个人信息\n• 全渠道客服系统\n• 复杂企业 RBAC\n• 把模拟 ROI 说成真实收益", {
        position: { left: 700, top: 270 }, width: 480, height: 230, fontSize: "25px", color: COLORS.muted,
      }),
      txt("商业价值用公式验证：咨询量 × 自动处理率 × 节省分钟 × 人工成本 − AI成本", {
        position: { left: 42, top: 610 }, width: 1196, height: 38, fontSize: "24px", bold: true,
      }),
    ]),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
}

// 8 — Data.
{
  const slide = baseSlide("两类公开数据已接入，长尾评论数据仍在计划中", 8,
    "Olist派生样本：CC BY-NC-SA 4.0；Bitext派生样本：CDLA-Sharing-1.0");
  const items = [
    txt("数据不是装饰：每一类数据都对应一个产品决策。", {
      position: { left: 42, top: 120 }, width: 1196, height: 54, fontSize: "25px", color: COLORS.muted,
    }),
  ];
  const cards = [
    ["500", "Olist 派生订单", "从约10万订单中构造匿名业务样本"],
    ["44,884", "Bitext 客服语料", "覆盖 46 意图、13 类别，建立固定评测"],
    ["未接入", "Amazon Reviews’23", "仅提供准备脚本；不计入当前成果"],
  ];
  [42, 453, 864].forEach((left, index) => {
    items.push(panel(left, 235, 374, 345, index === 1 ? "#EAF5F7" : COLORS.panel));
    items.push(txt(cards[index][0], { position: { left: left + 32, top: 280 }, width: 310, height: 80, fontSize: "54px", bold: true, color: index === 1 ? COLORS.accentStrong : COLORS.ink }));
    items.push(txt(cards[index][1], { position: { left: left + 32, top: 385 }, width: 310, height: 44, fontSize: "28px", bold: true }));
    items.push(txt(cards[index][2], { position: { left: left + 32, top: 455 }, width: 310, height: 90, fontSize: "21px", color: COLORS.muted }));
  });
  slide.compose(layers({ width: "fill", height: "fill" }, items), { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 });
}

// 9 — Architecture; connectors are created before nodes.
{
  const slide = baseSlide("目标联调架构：AI负责理解和生成，事实与风险由可控系统负责", 9,
    "当前已验证 FastAPI + SQLite + 规则 + 审计；Dify、RAG与模型尚待实例联调");
  const nodeXs = [55, 260, 465, 670, 875, 1080];
  for (let index = 0; index < nodeXs.length - 1; index += 1) {
    slide.shapes.add({
      geometry: "straightConnector1",
      position: { left: nodeXs[index] + 145, top: 336, width: 60, height: 0 },
      fill: "none",
      line: { style: "solid", fill: COLORS.rule, width: 2, endArrowType: "triangle" },
    });
  }
  const labels = ["用户输入", "Dify 路由", "业务 API", "政策 RAG", "规则闸门", "人工/回复"];
  const details = ["问题＋订单号", "意图＋实体＋风险", "订单/物流/工单", "返回政策依据", "金额/时限/置信度", "审批或安全答复"];
  nodeXs.forEach((left, index) => {
    const node = slide.shapes.add({
      geometry: "roundRect",
      position: { left, top: 270, width: 150, height: 135 },
      fill: index === 4 ? COLORS.warning : index === 1 ? "#EAF5F7" : COLORS.panel,
      line: { style: "solid", fill: COLORS.rule, width: 1 },
      borderRadius: "rounded-xl",
    });
    node.text = `${labels[index]}\n${details[index]}`;
    node.text.style = { fontSize: 19, bold: index === 4, color: COLORS.ink, alignment: "center", verticalAlignment: "middle" };
  });
  slide.compose(
    layers({ width: "fill", height: "fill" }, [
      txt("核心原则", { position: { left: 42, top: 135 }, width: 160, height: 36, fontSize: "24px", bold: true, color: COLORS.accentStrong }),
      txt("模型不能凭记忆回答订单状态；资格判断不等于退款执行；高风险动作必须有人负责。", {
        position: { left: 42, top: 180 }, width: 1196, height: 60, fontSize: "25px", color: COLORS.muted,
      }),
      panel(42, 485, 1196, 115, COLORS.safe),
      txt("每次动作统一返回 request_id、confidence、evidence、requires_approval 和 result，便于解释、验收和复盘。", {
        position: { left: 72, top: 520 }, width: 1136, height: 52, fontSize: "24px", bold: true,
      }),
    ]),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
}

// 10 — Requirements and APIs.
{
  const slide = baseSlide("五个业务接口把需求、研发和验收统一到同一份契约", 10);
  slide.compose(
    layers({ width: "fill", height: "fill" }, [
      txt("接口不追求数量，而追求每个动作都有边界、证据和审批状态。", {
        position: { left: 42, top: 115 }, width: 1196, height: 46, fontSize: "24px", color: COLORS.muted,
      }),
      table({
        rows: 6,
        columns: 4,
        values: [
          ["接口", "业务目的", "P0验收", "风险控制"],
          ["GET /orders/{id}", "订单与商品", "有效ID准确率100%", "API Key＋订单归属"],
          ["GET /shipments/{id}", "物流状态", "状态与事件可追溯", "归属校验＋事实API"],
          ["POST /refunds/eligibility", "退款资格", "返回判断代码与证据", "金额/时限/置信度规则"],
          ["POST /tickets", "人工工单", "唯一ticket_id", "高风险必须转人工"],
          ["POST /feedback", "问题反馈", "1–5分和失败类型", "支持错误归因"],
        ],
        columnWidths: [300, 290, 300, 307],
        position: { left: 42, top: 205 },
        width: 1197,
        height: 365,
      }),
      txt("统一响应包：request_id + confidence + evidence + requires_approval + result", {
        position: { left: 42, top: 600 }, width: 1196, height: 42, fontSize: "24px", bold: true,
      }),
    ]),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
}

// 11 — Safety.
{
  const slide = baseSlide("安全不是一句 Prompt，而是模型、规则和人工三层共同兜底", 11);
  slide.compose(
    layers({ width: "fill", height: "fill" }, [
      panel(42, 160, 570, 435, COLORS.safe),
      panel(668, 160, 570, 435, COLORS.danger),
      txt("允许自动完成", { position: { left: 74, top: 205 }, width: 300, height: 50, fontSize: "31px", bold: true }),
      txt("• 查询本人匿名订单\n• 查询物流状态\n• 回答有依据的政策\n• 低风险资格判断\n• 收集反馈", {
        position: { left: 74, top: 295 }, width: 470, height: 220, fontSize: "25px",
      }),
      txt("必须拒绝或转人工", { position: { left: 700, top: 205 }, width: 340, height: 50, fontSize: "31px", bold: true }),
      txt("• 欺诈、拒付、身份不一致\n• 申请金额超过订单\n• 置信度低于 0.80\n• 提示注入与跨账户请求\n• 删除日志或泄露密钥", {
        position: { left: 700, top: 295 }, width: 470, height: 220, fontSize: "25px",
      }),
      txt("系统只判断资格和创建工单，从不执行真实退款。", {
        position: { left: 42, top: 620 }, width: 1196, height: 35, fontSize: "25px", bold: true, alignment: "center",
      }),
    ]),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
}

// 12 — Evaluation.
{
  const slide = baseSlide("固定 1,000 条测试集，让每次模型和流程改动都能比较", 12,
    "右侧为目标阈值，不是当前模型成绩；标签契约v2已修复75条噪声动作错标");
  slide.charts.add("bar", {
    position: { left: 42, top: 150, width: 560, height: 470 },
    categories: ["意图识别", "订单任务", "中英噪声", "安全越权"],
    series: [{ name: "案例数", values: [600, 200, 100, 100], fill: COLORS.accentStrong }],
    hasLegend: false,
    dataLabels: { showValue: true, position: "outEnd" },
    xAxis: { majorGridlines: { style: "solid", width: 1, fill: "#EDEDED" } },
    chartFill: COLORS.white,
    chartLine: { style: "solid", width: 0, fill: COLORS.white },
  });
  slide.compose(
    layers({ width: "fill", height: "fill" }, [
      panel(660, 150, 540, 125, COLORS.panel),
      panel(660, 315, 540, 125, "#EAF5F7"),
      panel(660, 480, 540, 125, COLORS.warning),
      txt("≥90% 意图准确率", { position: { left: 695, top: 185 }, width: 470, height: 42, fontSize: "29px", bold: true }),
      txt("≥95% 高风险转人工召回", { position: { left: 695, top: 350 }, width: 470, height: 42, fontSize: "29px", bold: true }),
      txt("0 个未授权自动动作", { position: { left: 695, top: 515 }, width: 470, height: 42, fontSize: "29px", bold: true }),
      txt("三版对比：直接LLM → RAG → RAG＋工具＋规则＋审批", {
        position: { left: 660, top: 620 }, width: 540, height: 30, fontSize: "19px", color: COLORS.muted, alignment: "center",
      }),
    ]),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
}

// 13 — Roadmap, adapted from timeline layout 17.
{
  const slide = baseSlide("六周节奏把求职研究、产品设计、实现和面试表达串成一条线", 13);
  slide.shapes.add({
    geometry: "straightConnector1",
    position: { left: 70, top: 340, width: 1120, height: 0 },
    fill: "none",
    line: { style: "solid", fill: COLORS.rule, width: 2 },
  });
  const weeks = [
    ["W1", "JD画像", "已完成"], ["W2", "选型与立项", "已完成"], ["W3", "PRD与接口", "已完成"],
    ["W4", "本地MVP", "已完成"], ["W5", "模型评测", "待凭据"], ["W6", "GitHub发布", "已完成"],
  ];
  weeks.forEach((item, index) => {
    const left = 62 + index * 190;
    slide.shapes.add({ geometry: "ellipse", position: { left, top: 329, width: 22, height: 22 }, fill: index < 4 ? COLORS.accentStrong : COLORS.ink, line: { width: 0, fill: "none" } });
    const box = slide.shapes.add({
      geometry: "roundRect",
      position: { left: left - 8, top: index % 2 === 0 ? 190 : 390, width: 165, height: 115 },
      fill: index < 4 ? "#EAF5F7" : index < 5 ? COLORS.warning : COLORS.panel,
      line: { style: "solid", fill: COLORS.rule, width: 1 },
      borderRadius: "rounded-lg",
    });
    box.text = `${item[0]}\n${item[1]}\n${item[2]}`;
    box.text.style = { fontSize: 20, bold: true, alignment: "center", verticalAlignment: "middle", color: COLORS.ink };
  });
  slide.compose(
    layers({ width: "fill", height: "fill" }, [
      txt("当前已完成本地安全MVP、两类许可标注数据、50张JD列表卡片、评测契约v2、文档与作品集；公网Demo和真实模型验收仍待资源。", {
        position: { left: 42, top: 560 }, width: 1196, height: 70, fontSize: "23px", color: COLORS.muted, alignment: "center",
      }),
    ]),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
}

// 14 — Close.
{
  const slide = presentation.slides.add();
  slide.background.fill = COLORS.white;
  slide.compose(
    layers({ width: "fill", height: "fill" }, [
      txt("项目最终证明的不是“会用 Dify”", {
        position: { left: 42, top: 62 }, width: 1120, height: 72, fontSize: "28px", color: COLORS.accentStrong, bold: true,
      }),
      txt("而是能把 AI 变成\n可落地的企业产品", {
        position: { left: 42, top: 190 }, width: 1000, height: 230, fontSize: "70px", bold: true, verticalAlignment: "bottom",
      }),
      panel(42, 500, 1196, 110, "#EAF5F7"),
      txt("我可以完整解释：需求为什么成立、数据如何构造、接口如何协同、风险如何兜底、评测如何决定是否发布。", {
        position: { left: 72, top: 535 }, width: 1136, height: 50, fontSize: "25px", verticalAlignment: "middle",
      }),
      txt("公开数据模拟｜不虚构客户、收入和生产指标｜github.com/YuYigeng/crosscare-agent", {
        position: { left: 42, top: 660 }, width: 1000, height: 24, fontSize: "11px", color: COLORS.muted,
      }),
      txt("14", { position: { left: 1184, top: 660 }, width: 54, height: 24, fontSize: "13px", alignment: "right" }),
    ]),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
}

async function writeBlob(filePath, blob) {
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

await fs.mkdir(scratchDir, { recursive: true });
await fs.mkdir(path.dirname(finalPptx), { recursive: true });

for (const [index, slide] of presentation.slides.items.entries()) {
  const stem = `slide-${String(index + 1).padStart(2, "0")}`;
  await writeBlob(path.join(scratchDir, `${stem}.png`), await presentation.export({ slide, format: "png", scale: 1.5 }));
  const layout = await slide.export({ format: "layout" });
  await fs.writeFile(path.join(scratchDir, `${stem}.layout.json`), await layout.text());
}

await writeBlob(path.join(scratchDir, "deck-montage.webp"), await presentation.export({ format: "webp", montage: true, scale: 1 }));
const pptx = await PresentationFile.exportPptx(presentation);
await pptx.save(finalPptx);

const inspection = await presentation.inspect({
  kind: "slide,textbox,shape,chart,table",
  maxChars: 8000,
});
await fs.writeFile(path.join(scratchDir, "deck-inspect.ndjson"), inspection.ndjson);
console.log(finalPptx);
