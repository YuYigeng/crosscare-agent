#!/usr/bin/env python3
import csv
import json
import statistics
from collections import Counter
from pathlib import Path


SOURCE = Path("research/jd_samples.csv")
OUTPUT_JSON = Path("outputs/jd_summary.json")
OUTPUT_MD = Path("docs/11_jd_insights.md")


COMPETENCY_KEYWORDS = {
    "业务洞察": {"场景洞察", "行业调研", "市场调研", "用户研究", "商业模式", "客户需求", "业务拆解"},
    "产品基本功": {"产品规划", "PRD", "需求分析", "全生命周期", "版本规划", "原型", "路线图"},
    "AI技术理解": {"大模型", "RAG", "Agent", "工作流", "MaaS", "CV", "NLP", "语音AI"},
    "数据评测": {"数据分析", "效果复盘", "质量标准", "数据洞察", "AI安全"},
    "项目交付": {"项目管理", "实施", "交付", "联调", "上线", "风险", "里程碑"},
    "沟通商业化": {"跨团队", "客户沟通", "售前", "商业化", "方案", "业务结果"},
}


def main() -> None:
    with SOURCE.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 50:
        raise ValueError(f"expected 50 JD rows, got {len(rows)}")

    education = Counter(row["education"] for row in rows)
    experience = Counter(row["experience"] for row in rows)
    tracks = Counter(row["track"] for row in rows)
    tags = Counter(tag for row in rows for tag in row["skill_tags"].split("|") if tag)
    midpoints = [(float(row["salary_min_k"]) + float(row["salary_max_k"])) / 2 for row in rows]

    competency_counts = Counter()
    for row in rows:
        text = f"{row['responsibilities_summary']}|{row['skill_tags']}"
        for competency, keywords in COMPETENCY_KEYWORDS.items():
            if any(keyword in text for keyword in keywords):
                competency_counts[competency] += 1

    accessible = [
        row
        for row in rows
        if row["education"] in {"大专", "学历不限"} or row["experience"] in {"经验不限", "1-3年"}
    ]
    target_band = [row for row in rows if float(row["salary_min_k"]) <= 18 and float(row["salary_max_k"]) >= 12]

    summary = {
        "sample_size": len(rows),
        "collected_at": rows[0]["collected_at"],
        "salary_midpoint_median_k": statistics.median(midpoints),
        "education": dict(education),
        "experience": dict(experience),
        "tracks": dict(tracks.most_common()),
        "top_tags": tags.most_common(15),
        "competency_coverage": dict(competency_counts),
        "accessible_count": len(accessible),
        "target_band_overlap_count": len(target_band),
        "unique_source_pages": len({row["source_url"] for row in rows}),
        "evidence_level": "public search-result cards; job details require re-verification",
    }
    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    education_lines = "\n".join(f"- {name}：{count}个（{count / len(rows):.0%}）" for name, count in education.most_common())
    competency_lines = "\n".join(
        f"- {name}：{count}个岗位出现可识别要求（{count / len(rows):.0%}）"
        for name, count in competency_counts.most_common()
    )
    tag_lines = "、".join(f"{tag}({count})" for tag, count in tags.most_common(12))
    accessible_lines = "\n".join(
        f"- {row['company']}｜{row['role']}｜{row['salary_min_k']}-{row['salary_max_k']}K｜{row['experience']}｜{row['education']}"
        for row in accessible[:12]
    )

    report = f"""# 深圳 AI 产品岗位洞察（50条定向样本）

采集日期：{rows[0]['collected_at']}。样本来自 {summary['unique_source_pages']} 个 BOSS 直聘公开搜索/列表页中的 50 张职位卡片，不等同于 50 个独立职位详情页；职位状态、公司—岗位配对和完整要求必须在投递前再次核验。

## 核心结论

- 当前定向样本的薪资区间中点中位数为 {summary['salary_midpoint_median_k']:.1f}K，不能外推为深圳市场总体薪资。
- 本科要求 {education.get('本科', 0)} 个，占 {education.get('本科', 0) / len(rows):.0%}；大专或学历不限共 {education.get('大专', 0) + education.get('学历不限', 0)} 个。
- 经验不限或1–3年岗位共 {sum(1 for row in rows if row['experience'] in {'经验不限', '1-3年'})} 个；对零产品经验仍不友好。
- 与12–18K目标薪资有重叠的岗位 {len(target_band)} 个，主要集中在初级产品、AI实施、售前方案和垂直SaaS。
- 高频标签：{tag_lines}。

## 学历分布

{education_lines}

## 六类能力覆盖

{competency_lines}

## 对当前候选人的策略

1. 主投垂直SaaS、AI创业团队和解决方案厂商，并行投AI产品、实施、售前和产品助理。
2. 作品集必须证明PRD、RAG/Agent、业务API、评测、项目推进和商业模型，避免只展示聊天界面。
3. 当前简历可突出本地可运行 Demo、1,000 条评测集和可审计业务流程；只有 GitHub 与公网 Demo 实际发布后才能写入对应链接。
4. 不把大厂作为第一阶段成功标准；优先获得第一段真实AI交付经历。

## 相对可进入岗位样本

{accessible_lines}

## 能力—作品证据映射

| JD要求 | CrossCare证据 |
|---|---|
| 需求分析与PRD | BRD、PRD、用户故事、验收条件 |
| RAG与知识库 | 售后政策库、依据率指标 |
| Agent与工作流 | Dify DSL、工具调用、人工审批 |
| 数据分析与评测 | 1,000条测试集、三版实验、错误归因 |
| 项目交付 | RACI、Sprint、部署手册、回滚方案 |
| 商业化 | ROI模型、成本监控、目标岗位策略 |

## 数据限制

- 样本来自公开列表而非BOSS完整数据库，存在推荐算法和关键词偏差。
- 50 条记录只对应 {summary['unique_source_pages']} 个列表页 URL，并非独立职位详情链接；当前属于求职方向探索样本，不适合作为严谨劳动力市场研究。
- 公司—岗位配对、职位是否仍开放和完整 JD 尚未逐条二次核验，定向投递前必须重新打开详情页确认。
- 职责只记录公开摘要，不推断未展示的完整任职要求。
- 统计用于求职方向判断，不代表深圳市场官方统计。
"""
    OUTPUT_MD.write_text(report, encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
