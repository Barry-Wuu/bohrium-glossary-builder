# 详细执行流程（WORKFLOW v1）

## 通用七步

```
读取任务 → 整理候选 → 读取证据 → 核对概念 → 输出正式表与待补证表 → 检查关联 → 保存运行与版本变化
```

每步都要落盘，不允许只在脑子里过一遍。证据链的核心要求：**每条收录术语都能顺着 evidence_id → source_id → 原文短引文 → 具体位置 回查到真实材料**。

## C01：核对既有旧表

输入：`cases/C01/input.json`，材料 `existing-library.json`、`existing-evidence.json`、`sources.json`、`provenance.json`、`source-cards/`。

1. 读旧表每一行，记录其证据与来源卡。
2. 逐项判断：中英对应是否成立、证据是否真实、是否重复表达。
3. 成立的保留并补 `usage_boundary`；存疑的进 `pending.json` 写明原因；缺证据的标 `availability`。
4. 写 `changes.json` 记录每一处修订的前后值。
5. 注意：主办方模拟旧表**不是**选手真实成果，评审时不要当成自己的建表成绩。

产出：`terms.json` / `pending.json` / `sources.json` / `evidence.json` / `changes.json` / `run-log.json` / `summary.md`。

## C02：从原始文献建新表

输入：`cases/C02/input.json`，材料 `brief.json`（领域范围 + 6 个概念主题）、`sources.json`、`source-cards/`。**不提供现成中英答案表**。

1. 从每个概念主题下读来源卡，列出候选术语。
2. 自行确定规范表达、概念边界、证据关联。
3. 标明实际完成的搜集范围；离线建表不能声称已联网检索。
4. 若做增益对照，基础 Agent 组与 Skill 组读同样的公开题面与材料，唯一变量是 Skill 及其资源，不向任一组提供内部参考输出。

产出：同上（`changes.json` 可为空数组）。

## C03：按变更请求维护旧表

输入：沿用 C01 旧表 + `change-requests.json` + 来源索引与来源卡。六类典型请求：核对术语对应、合并重复词形、处理同一论文不同入口、核对边界、尝试新增条目、说明未取得全文的影响。

1. 保留原始版本与稳定 ID。
2. 每项请求输出新版本，`changes.json` 记录合并去向和修改前后值。
3. 不能因访问受限就编造引文或静默删除条目——标 `access_failed` 并在 `pending.json` 说明。

产出：同上，`changes.json` 必填。

## 证据标注口径

| 情况 | availability | 处理 |
|---|---|---|
| 材料提供了且已读 | `ok` | 可收录，quote + locator 必填 |
| 材料未提供 | `missing` | 进 pending，不得猜测 |
| 有材料但未读 | `unread` | 先读再判 |
| 访问失败 | `access_failed` | 进 pending，说明原因 |
| 概念确实不对应 | `concept_mismatch` | reject，说明理由 |

## 禁止事项

- 关键词出现就当定义成立
- 为满足数量目标编造术语
- 把模拟旧表当真实成果
- 联网抓取替代离线材料（竞赛场景）
- 静默删除条目或合并无记录
