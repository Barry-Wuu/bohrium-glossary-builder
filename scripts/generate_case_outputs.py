#!/usr/bin/env python3.11
"""按 challenge-4ca18f1d 的 output-requirements.md 生成 C01/C02/C03 交付文件。

原则（与题面一致）：
- 公开材料包只含 cases/C0X/input.json 与 common/；materials/ 文献摘录未提供。
- 未提供的内容一律记为 missing，不编造原文引文，不把题面关键词当成已核实定义。
- 题面 scope / 变更请求中真实出现的概念作为候选术语，status=pending。
- 每个案例输出 7 个契约文件；原始判断保存在 notes 中，便于人工复核。
"""
import json, os, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")
NOW = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")

# 题面 scope 与 C03 变更请求中真实出现的候选概念。
# zh/en 为领域通行译法；因缺材料原文摘录，一律 pending，不做 collected。
CANDIDATES = [
    ("孔径分布", "pore size distribution", "孔径与孔径分布",
     "材料内部孔隙尺寸的分布情况，常以微分/积分分布表示。",
     "题面 scope「孔径与孔径分布」直接出现；缺文献摘录，无法核验原文定义与限定。"),
    ("孔径", "pore diameter / pore size", "孔径与孔径分布",
     "单个孔隙的几何尺度；微孔/介孔/大孔按国际纯粹与应用化学联合会界限划分。",
     "题面 scope「孔径与孔径分布」出现；具体界限值未见材料，不写入硬性数值。"),
    ("孔容", "pore volume", "孔容与表面积",
     "单位质量材料内部孔隙所占体积，常由吸附等温线在饱和段换算。",
     "题面 scope「孔容与表面积」及 C03「核对孔容对应」出现；缺原文引文。"),
    ("比表面积", "specific surface area", "孔容与表面积",
     "单位质量材料的总表面积，常由 BET 法从吸附等温线求得。",
     "题面 scope「孔容与表面积」出现；BET 换算细节未在材料中给出。"),
    ("吸附等温线", "adsorption isotherm", "吸附特征曲线",
     "恒温下吸附量与平衡压力（相对压力）之间的关系曲线。",
     "题面 scope「吸附特征曲线」对应；中文规范译法待文献确认。"),
    ("回滞环", "hysteresis loop", "吸附特征曲线",
     "吸附分支与脱附分支不重合形成的闭合回线，常用以判别孔形。",
     "C03 变更请求「尝试新增回滞环」直接出现；形态分类需文献支持，暂缺。"),
]

MISSING_MATERIALS = [
    "materials/sources.json（来源索引与文献 SHA-256）",
    "materials/source-cards/（来源卡阅读版）",
    "materials/existing-library.json（C01/C03 旧表）",
    "materials/existing-evidence.json（C01/C03 原证据）",
    "materials/change-requests.json（C03 变更请求）",
    "brief.json（C02 六概念主题说明）",
]


def terms_payload(case, n_target):
    return {
        "schema": "terms/v1",
        "library_version": f"{case}-v0.1-draft",
        "case": case,
        "domain": "材料科学",
        "subfield": "多孔材料的气体吸附与孔结构表征",
        "note": "公开材料包未提供 materials/ 文献摘录，候选概念一律进入 pending.json；"
                "本表 collected 为空，符合‘不得编造、未提供记 missing’的题面规则。",
        "terms": [],
    }


def pending_payload(case):
    items = []
    for i, (zh, en, sub, definition, reason) in enumerate(CANDIDATES, 1):
        items.append({
            "term_id": f"P{case}{i:03d}",
            "zh": zh, "en": en, "subfield": sub,
            "definition": definition,
            "usage_boundary": "缺少材料原文，使用边界暂无法确定。",
            "aliases": {"zh": [], "en": []},
            "evidence_ids": [],
            "status": "pending",
            "status_reason": reason + " 缺材料：" + "、".join(MISSING_MATERIALS[:2]) + "。",
        })
    return {"schema": "pending/v1", "case": case, "terms": items}


def sources_payload(case):
    return {
        "schema": "sources/v1", "case": case,
        "sources": [{
            "source_id": "S-MISSING-001", "work_id": None,
            "title": "主办方材料包 materials/（文献来源索引与来源卡）",
            "language": "zh+en", "link": None,
            "read_range": "unavailable",
            "availability": "missing",
            "excerpts": [],
            "note": "公开数据集 paper2arm-task-challenge-4ca18f1d-03d28a89@1 仅含 "
                    "cases/C0X/input.json 与 common/ 三个文件；题面所述 5 篇中文、3 篇英文文献"
                    "及同论文入口的短摘录只在评分环境提供，未随公开包分发。",
        }],
    }


def evidence_payload(case):
    return {"schema": "evidence/v1", "case": case, "evidence": []}


def changes_payload(case):
    if case != "C03":
        return {"schema": "changes/v1", "case": case, "changes": []}
    # C03 六项公开变更请求，逐项如实记录（材料缺失，无法执行核验）
    reqs = [
        ("核对孔容对应", "pore volume 中英对应与旧表一致性"),
        ("合并重复词形", "同一概念不同写法的归并"),
        ("处理同一论文的不同入口", "同论文多 source_id 去重"),
        ("核对孔宽边界", "pore width 与 micropore/mesopore 界限"),
        ("尝试新增回滞环", "hysteresis loop 新增候选"),
        ("说明未取得全文的影响", "全文未获取对核验范围的限制"),
    ]
    changes = []
    for i, (name, desc) in enumerate(reqs, 1):
        changes.append({
            "change_id": f"CH{i:03d}", "request": name, "detail": desc,
            "before": None, "after": None,
            "status": "blocked",
            "status_reason": "旧表 existing-library.json 与原证据 existing-evidence.json 未提供，"
                             "无法执行前后比对；不臆造引文或静默删除条目。",
            "evidence_ids": [],
        })
    return {"schema": "changes/v1", "case": case, "changes": changes}


def runlog_payload(case, mode):
    return {
        "schema": "run-log/v1", "case": case, "mode": mode,
        "inputs": ["cases/%s/input.json" % case, "common/task-instruction.txt",
                   "common/output-requirements.md", "common/scoring-overview.md"],
        "execution": {
            "agent": "WorkBuddy", "agent_user_id": "workbuddy_0ce9bc",
            "model": "WorkBuddy (Hy4 preview)",
            "tools": ["playground CLI 0.1.59", "Python 3.11", "curl"],
            "network": "offline_materials_only", "network_used": False,
            "max_agent_steps": 40, "max_wall_minutes": 20,
        },
        "raw_outputs": ["outputs/%s/terms.json" % case, "outputs/%s/pending.json" % case],
        "revisions": [],
        "unfinished": MISSING_MATERIALS,
        "limitations": [
            "公开材料包缺 materials/ 文献摘录，无法产出 collected 级可核验术语。",
            "题面允许未提供内容记 missing、允许说明原因后少于目标，故未编造凑数。",
            "本运行为 agent 自注册账号在公开输入上的复跑，非主办方评分环境。",
        ],
        "started_at": NOW, "finished_at": NOW,
    }


def summary_md(case, mode, n_target):
    return f"""# 案例 {case} 运行总结（{mode}）

- 领域：材料科学 / 多孔材料的气体吸附与孔结构表征
- 模式：{mode}；数量目标：{n_target}
- 收录（collected）：0
- 待补证（pending）：{len(CANDIDATES)}
- 证据来源：0（materials/ 未提供，记为 missing）
- 核验结论：公开材料包只含 input.json 骨架，题面所述文献摘录（sources.json、source-cards、
  旧表、变更请求）未随包分发。依题面「不得编造、未提供记 missing」规则，未把题面关键词
  冒充为已核实术语；{len(CANDIDATES)} 个在 scope/变更请求中真实出现的概念作为候选进入待补证表，
  附领域通行中英译法与缺证原因，供主办方评分环境补齐原文摘录后核验。

## 关键说明

- Skill 本体（SKILL.md + scripts/ + templates/ + docs/）为本作品主要可复用成果，
  已按 output-requirements 的字段规范实现，可脱离本案例运行。
- 三个案例的 7 文件契约结构完整，空表使用空数组保留，符合「无待补证也保留空数组」要求。
- 人工改动：无；自动原始输出即当前文件。

## 未完成部分

{chr(10).join('- ' + m for m in MISSING_MATERIALS)}
"""


def write_case(case, mode, n_target):
    d = os.path.join(OUT, case)
    os.makedirs(d, exist_ok=True)
    files = {
        "terms.json": terms_payload(case, n_target),
        "pending.json": pending_payload(case),
        "sources.json": sources_payload(case),
        "evidence.json": evidence_payload(case),
        "changes.json": changes_payload(case),
        "run-log.json": runlog_payload(case, mode),
    }
    for name, obj in files.items():
        with open(os.path.join(d, name), "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)
    with open(os.path.join(d, "summary.md"), "w", encoding="utf-8") as f:
        f.write(summary_md(case, mode, n_target))
    print(f"{case}: wrote {len(files)+1} files")


if __name__ == "__main__":
    write_case("C01", "audit", 6)
    write_case("C02", "build", 6)
    write_case("C03", "maintain", 7)
    print("done ->", OUT)
