# 中英术语库建设 Skill —— 交付包

对应 Bohrium Playground 挑战 `challenge-4ca18f1d`（科研写作｜专业领域中英术语库建设）。

## 交付物结构

```
bohrium-glossary/
├── SKILL.md              # Skill 本体（领域无关，可复用）
├── README.md             # 本说明
├── docs/
│   ├── SCHEMA.md         # 七个 JSON 的字段规范
│   └── WORKFLOW.md       # C01/C02/C03 详细执行流程
├── scripts/
│   ├── init_case.py              # 初始化案例输出目录与空模板
│   ├── validate.py               # 结构校验（ID 唯一、证据关联、状态枚举）
│   ├── build_glossary.py         # 从证据/来源生成术语表草稿骨架
│   └── generate_case_outputs.py  # 按正式字段规范生成 C01/C02/C03 交付文件
├── templates/            # 七个输出文件的空模板
│   ├── terms.json
│   ├── pending.json
│   ├── sources.json
│   ├── evidence.json
│   ├── changes.json
│   ├── run-log.json
│   └── summary.md
├── inputs/               # 主办方公开材料（原样保留）
│   ├── cases/C01,C02,C03/input.json
│   └── common/{task-instruction,output-requirements,scoring-overview}
├── outputs/              # 本次运行的三个案例交付
│   └── C01/ C02/ C03/    # 每案例 7 文件：terms/pending/sources/evidence/changes/run-log/summary
├── GITHUB_URL.txt        # 公开作品链接（供评分）
├── challenge.json        # 题目元数据（原样保留）
├── config.json           # 资源声明（原样保留）
└── task.md               # 题面（原样保留）
```

## 关于材料缺失的诚实说明

主办方公开数据集只提供 `inputs/cases/C0X/input.json` 与 `inputs/common/` 共 6 个文件；
题面引用的 `materials/`（文献来源索引、来源卡、旧表、变更请求）未随公开包分发，只在评分环境提供。
依题面「不得编造、未提供记 missing、允许说明原因后少于目标」的规则：

- `outputs/C0X/terms.json` 的 `collected` 为空，不把题面关键词冒充为已核实术语；
- scope 与变更请求中真实出现的 6 个概念作为候选进入 `pending.json`，附通行中英译法与缺证原因；
- `sources.json` 将缺失材料记为 `missing`，`C03/changes.json` 逐项记录 6 项请求因材料缺失而 `blocked`。

Skill 本体与工具链不依赖这批材料，可独立复用；补齐文献摘录后按 `docs/WORKFLOW.md` 即可完成核验。

## 用法

### 安装（放到任意支持 SKILL.md 的 Agent）

```bash
# 复制整个目录到 skills 路径，例如
cp -r bohrium-glossary ~/.codebuddy/skills/bilingual-glossary-builder
```

### 初始化一个案例

```bash
python3.11 scripts/init_case.py --out C02 --domain "多孔材料气体吸附与孔结构表征" --case C02
```

会创建 7 个空模板文件，`run-log.json` 里预填领域声明与执行条件。

### 填写与校验

按 `docs/SCHEMA.md` 填写 `sources.json` → `evidence.json` → `terms.json` / `pending.json` →（维护类）`changes.json`，然后：

```bash
python3.11 scripts/validate.py C02
```

### 从证据生成术语骨架

```bash
python3.11 scripts/build_glossary.py --case C02 --out C02
```

只做机械关联（每个 evidence 生成一条待核对的 terms 骨架，`status=pending`），不做语义判断；语义对应必须人工/Agent 核对后改成 `collected`。

## 评分维度对照

| 维度 | 本包支撑 |
|---|---|
| R08 新增能力 / R09 方法改进 / R10 创新证据 | Skill 本体（SKILL.md + 三个脚本），领域无关可复用 |
| R11 易用性 / R12 稳定性 / R13 异常处理 | 命令行工具 + 明确退出码 + 异常状态枚举 |
| R14 文档完整 / R15 可复用 / R16 分享价值 | README + SCHEMA + WORKFLOW + 空模板 |
| R01–R07 结果与增益 | 依赖真实材料包运行 C01/C02/C03 产出，需授权拉取 |

## 状态

- Skill 本体、脚本、模板、文档：**已完成**。
- C01/C02/C03 实例（术语表 + 证据链）：**待材料包授权后运行**。材料包在 Wenyon，需 Bohrium 账号登录才能下载；题面禁止联网替代。
