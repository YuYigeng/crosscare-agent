import fs from "node:fs/promises";
import path from "node:path";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const root = process.cwd();
const outputPath = path.join(root, "outputs", "CrossCare_JD_Analysis.xlsx");

function parseCsv(text) {
  const rows = [];
  let row = [];
  let field = "";
  let quoted = false;
  for (let index = 0; index < text.length; index += 1) {
    const char = text[index];
    const next = text[index + 1];
    if (char === '"' && quoted && next === '"') {
      field += '"';
      index += 1;
    } else if (char === '"') {
      quoted = !quoted;
    } else if (char === "," && !quoted) {
      row.push(field);
      field = "";
    } else if ((char === "\n" || char === "\r") && !quoted) {
      if (char === "\r" && next === "\n") index += 1;
      row.push(field);
      if (row.some((value) => value !== "")) rows.push(row);
      row = [];
      field = "";
    } else {
      field += char;
    }
  }
  if (field || row.length) {
    row.push(field);
    rows.push(row);
  }
  return rows;
}

function styleTitle(range) {
  range.format.fill = "#0F3D4C";
  range.format.font = { bold: true, color: "#FFFFFF", size: 20 };
  range.format.rowHeight = 34;
  range.format.verticalAlignment = "center";
}

function styleHeader(range) {
  range.format.fill = "#DCEEF3";
  range.format.font = { bold: true, color: "#12313A" };
  range.format.borders = { preset: "bottom", style: "medium", color: "#5D8894" };
  range.format.verticalAlignment = "center";
  range.format.wrapText = true;
}

function styleSection(range) {
  range.format.fill = "#EAF5F7";
  range.format.font = { bold: true, color: "#0F3D4C", size: 12 };
  range.format.borders = { preset: "bottom", style: "thin", color: "#8DB4BE" };
}

const jdCsv = parseCsv(await fs.readFile(path.join(root, "research", "jd_samples.csv"), "utf8"));
const githubCsv = parseCsv(await fs.readFile(path.join(root, "research", "github_selection.csv"), "utf8"));
const summary = JSON.parse(await fs.readFile(path.join(root, "outputs", "jd_summary.json"), "utf8"));

const workbook = Workbook.create();
const dashboard = workbook.worksheets.add("求职看板");
const jdSheet = workbook.worksheets.add("JD样本");
const competency = workbook.worksheets.add("能力矩阵");
const github = workbook.worksheets.add("GitHub选型");
const plan = workbook.worksheets.add("六周计划");
const tracker = workbook.worksheets.add("投递跟踪");

for (const sheet of [dashboard, jdSheet, competency, github, plan, tracker]) {
  sheet.showGridLines = false;
}

dashboard.getRange("A1:N1").merge();
dashboard.getRange("A1").values = [["深圳 AI 产品经理求职看板｜CrossCare Agent"]];
styleTitle(dashboard.getRange("A1:N1"));
dashboard.getRange("A2:N2").merge();
dashboard.getRange("A2").values = [["样本日期 2026-07-10｜50张卡片来自4个公开列表页；非独立详情链接，投递前需逐条复核"]];
dashboard.getRange("A2:N2").format.font = { color: "#5E6B70", italic: true, size: 10 };

const cards = [
  ["样本量", "=COUNTA('JD样本'!A2:A51)"],
  ["本科要求占比", "=COUNTIF('JD样本'!J2:J51,\"本科\")/COUNTA('JD样本'!A2:A51)"],
  ["薪资中位数(K)", "=MEDIAN('JD样本'!S2:S51)"],
  ["12–18K重叠岗位", "=COUNTIF('JD样本'!T2:T51,\"是\")"],
];
const cardRanges = ["A4:B6", "D4:E6", "G4:H6", "J4:K6"];
cards.forEach(([label, formula], index) => {
  const range = dashboard.getRange(cardRanges[index]);
  range.format.fill = index === 1 ? "#FFF3D6" : "#EAF5F7";
  range.format.borders = { preset: "outside", style: "thin", color: "#9FB8BF" };
  const [left, right] = cardRanges[index].split(":");
  const startColumn = left.match(/[A-Z]+/)[0];
  const endColumn = right.match(/[A-Z]+/)[0];
  dashboard.getRange(`${startColumn}4:${endColumn}4`).merge();
  dashboard.getRange(`${startColumn}5:${endColumn}6`).merge();
  dashboard.getRange(`${startColumn}4`).values = [[label]];
  dashboard.getRange(`${startColumn}5`).formulas = [[formula]];
  dashboard.getRange(`${startColumn}4`).format.font = { bold: true, color: "#31545E", size: 11 };
  dashboard.getRange(`${startColumn}5`).format.font = { bold: true, color: "#0F3D4C", size: 22 };
  dashboard.getRange(`${startColumn}5`).format.horizontalAlignment = "center";
  dashboard.getRange(`${startColumn}5`).format.verticalAlignment = "center";
});
dashboard.getRange("D5").format.numberFormat = "0%";
dashboard.getRange("G5").format.numberFormat = "0.0";

dashboard.getRange("A8:B8").values = [["学历", "岗位数"]];
styleHeader(dashboard.getRange("A8:B8"));
const educationNames = ["本科", "大专", "学历不限", "硕士"];
dashboard.getRange("A9:A12").values = educationNames.map((name) => [name]);
dashboard.getRange("B9").formulas = [["=COUNTIF('JD样本'!J$2:J$51,A9)"]];
dashboard.getRange("B9:B12").fillDown();

dashboard.getRange("D8:E8").values = [["经验", "岗位数"]];
styleHeader(dashboard.getRange("D8:E8"));
const experienceNames = ["经验不限", "1-3年", "3-5年", "5-10年"];
dashboard.getRange("D9:D12").values = experienceNames.map((name) => [name]);
dashboard.getRange("E9").formulas = [["=COUNTIF('JD样本'!I$2:I$51,D9)"]];
dashboard.getRange("E9:E12").fillDown();

dashboard.getRange("A15:B15").values = [["六类能力", "覆盖岗位数"]];
styleHeader(dashboard.getRange("A15:B15"));
const competencyRows = Object.entries(summary.competency_coverage);
dashboard.getRange(`A16:B${15 + competencyRows.length}`).values = competencyRows;

dashboard.getRange("D15:E15").values = [["岗位方向", "样本数"]];
styleHeader(dashboard.getRange("D15:E15"));
const trackRows = Object.entries(summary.tracks).slice(0, 8);
dashboard.getRange(`D16:E${15 + trackRows.length}`).values = trackRows;

const educationChart = dashboard.charts.add("column", dashboard.getRange("A8:B12"));
educationChart.titleText = "本科要求占绝对多数";
educationChart.hasLegend = false;
educationChart.setPosition("G8", "N20");
educationChart.titleTextStyle.fontSize = 12;

const competencyChart = dashboard.charts.add("bar", dashboard.getRange(`A15:B${15 + competencyRows.length}`));
competencyChart.titleText = "JD能力要求覆盖（样本数）";
competencyChart.hasLegend = false;
competencyChart.setPosition("G22", "N36");
competencyChart.titleTextStyle.fontSize = 12;

dashboard.getRange("A26:E26").merge();
dashboard.getRange("A26").values = [["行动结论"]];
styleSection(dashboard.getRange("A26:E26"));
dashboard.getRange("A27:E31").merge();
dashboard.getRange("A27").values = [[
  "优先投垂直SaaS、AI创业团队和解决方案厂商；并行投AI产品、实施、售前和产品助理。GitHub已发布：https://github.com/YuYigeng/crosscare-agent；公网Demo待云端完成后再添加。"
]];
dashboard.getRange("A27:E31").format.wrapText = true;
dashboard.getRange("A27:E31").format.fill = "#FFF8E8";
dashboard.getRange("A27:E31").format.verticalAlignment = "top";

const jdHeaders = [...jdCsv[0], "salary_midpoint_k", "target_12_18_overlap", "entry_accessibility"];
jdSheet.getRangeByIndexes(0, 0, 1, jdHeaders.length).values = [jdHeaders];
styleHeader(jdSheet.getRangeByIndexes(0, 0, 1, jdHeaders.length));
const jdData = jdCsv.slice(1).map((row) => row.map((value, index) => [0, 4, 5, 6].includes(index) ? Number(value) : value));
jdSheet.getRangeByIndexes(1, 0, jdData.length, jdCsv[0].length).values = jdData;
jdSheet.getRange("S2").formulas = [["=(E2+F2)/2"]];
jdSheet.getRange("S2:S51").fillDown();
jdSheet.getRange("T2").formulas = [["=IF(AND(E2<=18,F2>=12),\"是\",\"否\")"]];
jdSheet.getRange("T2:T51").fillDown();
jdSheet.getRange("U2").formulas = [["=IF(OR(J2=\"大专\",J2=\"学历不限\",I2=\"经验不限\",I2=\"1-3年\"),\"相对可进入\",\"门槛较高\")"]];
jdSheet.getRange("U2:U51").fillDown();
jdSheet.freezePanes.freezeRows(1);
jdSheet.freezePanes.freezeColumns(4);
jdSheet.getRange("A1:U51").format.wrapText = false;
jdSheet.getRange("C2:D51").format.wrapText = true;
jdSheet.getRange("O2:R51").format.wrapText = true;
jdSheet.getRange("B2:B51").format.numberFormat = "yyyy-mm-dd";
jdSheet.getRange("E2:G51").format.numberFormat = "0";
jdSheet.getRange("S2:S51").format.numberFormat = "0.0";
jdSheet.getRange("T2:T51").conditionalFormats.add("containsText", { text: "是", format: { fill: "#DFF3E4", font: { color: "#176B3A", bold: true } } });

const widths = {
  A: 7, B: 12, C: 28, D: 22, E: 10, F: 10, G: 10, H: 20, I: 12, J: 12, K: 18,
  L: 14, M: 14, N: 16, O: 44, P: 34, Q: 44, R: 18, S: 16, T: 18, U: 18,
};
for (const [column, width] of Object.entries(widths)) jdSheet.getRange(`${column}:${column}`).format.columnWidth = width;
jdSheet.getRange("1:1").format.rowHeight = 32;
jdSheet.getRange("2:51").format.rowHeight = 44;

competency.getRange("A1:H1").merge();
competency.getRange("A1").values = [["能力矩阵：必须具备—作品集可证明—短期无法补齐"]];
styleTitle(competency.getRange("A1:H1"));
competency.getRange("A3:F3").values = [["能力", "JD覆盖数", "必须具备", "CrossCare证据", "短期缺口", "下一步"]];
styleHeader(competency.getRange("A3:F3"));
const competencyMatrix = [
  ["业务洞察", summary.competency_coverage["业务洞察"], "场景与价值判断", "BRD、ROI、售后流程", "无真实行业访谈", "面试中主动说明并争取试点"],
  ["产品基本功", summary.competency_coverage["产品基本功"], "需求、PRD、优先级", "PRD、用户故事、验收", "无正式产品任职", "用文档与版本记录证明过程"],
  ["AI技术理解", summary.competency_coverage["AI技术理解"], "RAG、Agent、模型边界", "Dify、工具、规则、审批", "代码基础薄弱", "能解释数据流与接口即可"],
  ["数据评测", summary.competency_coverage["数据评测"], "指标、测试集、归因", "1,000条评测与回放", "无生产数据", "明确离线与生产指标边界"],
  ["项目交付", summary.competency_coverage["项目交付"], "排期、风险、验收", "Sprint、RACI、部署手册", "无真实团队", "不虚构成员，讲协作设计"],
  ["沟通商业化", summary.competency_coverage["沟通商业化"], "方案与结果表达", "ROI、3/10/20分钟故事", "无客户签约", "主投解决方案与实施入口"],
];
competency.getRange("A4:F9").values = competencyMatrix;
competency.getRange("A3:F9").format.wrapText = true;
competency.getRange("A:A").format.columnWidth = 16;
competency.getRange("B:B").format.columnWidth = 12;
competency.getRange("C:F").format.columnWidth = 28;
competency.getRange("4:9").format.rowHeight = 54;
competency.freezePanes.freezeRows(3);

const githubHeaders = githubCsv[0];
github.getRangeByIndexes(0, 0, 1, githubHeaders.length).values = [githubHeaders];
styleHeader(github.getRangeByIndexes(0, 0, 1, githubHeaders.length));
const githubRows = githubCsv.slice(1).map((row) => row.map((value, index) => index >= 2 && index <= 8 ? Number(value) : value));
github.getRangeByIndexes(1, 0, githubRows.length, githubHeaders.length).values = githubRows;
github.getRange("N1:S1").values = [["JD覆盖", "企业完整", "复现", "评测", "小白友好", "活跃许可"]];
github.getRange("N2:S2").values = [[0.3, 0.2, 0.2, 0.15, 0.1, 0.05]];
styleHeader(github.getRange("N1:S1"));
github.getRange("N2:S2").format.numberFormat = "0%";
github.getRange("I2").formulas = [["=C2*$N$2+D2*$O$2+E2*$P$2+F2*$Q$2+G2*$R$2+H2*$S$2"]];
github.getRange("I2:I6").fillDown();
github.getRange("I2:I6").format.numberFormat = "0.0";
github.getRange("A:J").format.columnWidth = 18;
github.getRange("B:B").format.columnWidth = 42;
github.getRange("J:J").format.columnWidth = 18;
github.freezePanes.freezeRows(1);
github.getRange("K1:L1").values = [["项目", "综合得分"]];
github.getRange("K2").formulas = [["=A2"]];
github.getRange("K2:K6").fillDown();
github.getRange("L2").formulas = [["=I2"]];
github.getRange("L2:L6").fillDown();
const selectionChart = github.charts.add("bar", github.getRange("K1:L6"));
selectionChart.titleText = "Dify综合得分最高";
selectionChart.hasLegend = false;
selectionChart.setPosition("L5", "R18");

plan.getRange("A1:G1").merge();
plan.getRange("A1").values = [["六周执行计划｜每周15–20小时"]];
styleTitle(plan.getRange("A1:G1"));
plan.getRange("A3:G3").values = [["周次", "学习主题", "实战产出", "验收出口", "计划小时", "状态", "备注"]];
styleHeader(plan.getRange("A3:G3"));
const planRows = [
  [1, "产品基本功与岗位画像", "50张JD卡片、能力矩阵", "投递前逐条复核", 18, "进行中", "当前仅4个列表页来源"],
  [2, "LLM/RAG/Agent与选型", "GitHub比较、数据、立项", "选型理由可讲清", 18, "已完成", "Dify为主底座"],
  [3, "PRD、流程、接口、指标", "BRD/PRD/接口/评测", "评审材料齐全", 18, "已完成", "进入MVP"],
  [4, "API、数据库、Docker", "FastAPI本地链路、Dify蓝图", "本地端到端Demo", 20, "进行中", "API已验收；Docker/Dify待资源"],
  [5, "评测、安全、错误归因", "标签契约v2、安全回归", "真实模型阈值通过", 20, "进行中", "框架完成；需百炼API"],
  [6, "上线、作品集、面试", "PPT、简历、GitHub", "GitHub与HTTPS可访问", 18, "进行中", "GitHub已发布；HTTPS待云资源"],
];
plan.getRange("A4:G9").values = planRows;
plan.getRange("F4:F20").dataValidation = { rule: { type: "list", values: ["待开始", "进行中", "已完成", "阻塞"] } };
plan.getRange("A3:G9").format.wrapText = true;
plan.getRange("A:A").format.columnWidth = 8;
plan.getRange("B:D").format.columnWidth = 28;
plan.getRange("E:F").format.columnWidth = 12;
plan.getRange("G:G").format.columnWidth = 24;
plan.getRange("4:9").format.rowHeight = 44;

tracker.getRange("A1:J1").merge();
tracker.getRange("A1").values = [["岗位投递跟踪｜优先AI产品、解决方案、实施、售前和产品助理"]];
styleTitle(tracker.getRange("A1:J1"));
tracker.getRange("A3:J3").values = [["JD_ID", "公司", "岗位", "薪资", "学历", "经验", "优先级", "状态", "投递日期", "下一步"]];
styleHeader(tracker.getRange("A3:J3"));
for (let row = 4; row <= 53; row += 1) {
  const sourceRow = row - 2;
  tracker.getRange(`A${row}`).formulas = [[`='JD样本'!A${sourceRow}`]];
  tracker.getRange(`B${row}`).formulas = [[`='JD样本'!D${sourceRow}`]];
  tracker.getRange(`C${row}`).formulas = [[`='JD样本'!C${sourceRow}`]];
  tracker.getRange(`D${row}`).formulas = [[`='JD样本'!E${sourceRow}&\"-\"&'JD样本'!F${sourceRow}&\"K\"`]];
  tracker.getRange(`E${row}`).formulas = [[`='JD样本'!J${sourceRow}`]];
  tracker.getRange(`F${row}`).formulas = [[`='JD样本'!I${sourceRow}`]];
}
tracker.getRange("G4:G53").dataValidation = { rule: { type: "list", values: ["高", "中", "低"] } };
tracker.getRange("H4:H53").dataValidation = { rule: { type: "list", values: ["待评估", "待投递", "已投递", "面试中", "已拒绝", "Offer"] } };
tracker.getRange("I4:I53").format.numberFormat = "yyyy-mm-dd";
tracker.getRange("A:A").format.columnWidth = 8;
tracker.getRange("B:C").format.columnWidth = 26;
tracker.getRange("D:H").format.columnWidth = 14;
tracker.getRange("I:I").format.columnWidth = 14;
tracker.getRange("J:J").format.columnWidth = 30;
tracker.freezePanes.freezeRows(3);

await fs.mkdir(path.dirname(outputPath), { recursive: true });
const output = await SpreadsheetFile.exportXlsx(workbook);
await output.save(outputPath);

const inspect = await workbook.inspect({
  kind: "table",
  range: "求职看板!A1:N36",
  include: "values,formulas",
  tableMaxRows: 36,
  tableMaxCols: 14,
});
console.log(inspect.ndjson);

const errors = await workbook.inspect({
  kind: "match",
  searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A",
  options: { useRegex: true, maxResults: 100 },
  summary: "final formula error scan",
});
console.log(errors.ndjson);

for (const [sheetName, range] of [
  ["求职看板", "A1:N36"],
  ["JD样本", "A1:U18"],
  ["能力矩阵", "A1:F9"],
  ["GitHub选型", "A1:R18"],
  ["六周计划", "A1:G9"],
  ["投递跟踪", "A1:J18"],
]) {
  const preview = await workbook.render({ sheetName, range, scale: 1.4, format: "png" });
  await fs.writeFile(path.join(root, "outputs", `preview_${sheetName}.png`), new Uint8Array(await preview.arrayBuffer()));
}

console.log(outputPath);
