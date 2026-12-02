# 输出字段规范（SCHEMA v1）

七个文件互相引用，主键与外键必须能对上。所有 ID 用稳定字符串，一经分配不改。

## terms.json

```json
{
  "schema": "terms/v1",
  "domain": "领域声明",
  "case": "C01|C02|C03",
  "terms": [
    {
      "id": "T0001",
      "zh": "中文术语",
      "en": "English term",
      "subdomain": "子方向",
      "definition": "简要定义（依据证据，不臆测）",
      "usage_boundary": "使用边界/适用条件",
      "aliases": {"zh": [], "en": []},
      "evidence_ids": ["E0001"],
      "status": "collected|pending|rejected",
      "note": "可选备注：为何收录/归并/拒绝"
    }
  ]
}
```

## evidence.json

```json
{
  "schema": "evidence/v1",
  "evidence": [
    {
      "id": "E0001",
      "source_id": "S001",
      "quote": "真实原文短引文（逐字，不改写）",
      "locator": "具体位置：页码/章节/段落/行号",
      "read_range": "实际阅读范围，如 pp.12-15 / §3.2 全文",
      "term_ids": ["T0001"],
      "availability": "ok|missing|unread|access_failed|concept_mismatch"
    }
  ]
}
```

## sources.json

```json
{
  "schema": "sources/v1",
  "sources": [
    {
      "id": "S001",
      "title": "文献标题",
      "authors": [],
      "year": "",
      "identifier": "DOI/ISBN/arXiv/URL",
      "version": "版本",
      "sha256": "文件哈希（若有）",
      "read_range": "实际阅读范围",
      "source_card": "相对路径，如 source-cards/S001.md",
      "note": ""
    }
  ]
}
```

## pending.json

```json
{
  "schema": "pending/v1",
  "items": [
    {
      "id": "P0001",
      "zh": "候选中文",
      "en": "candidate English",
      "reason": "待补证原因：证据不足/概念存疑/仅关键词命中",
      "need": "需要补什么证据",
      "related_term_ids": []
    }
  ]
}
```

## changes.json（C03 维护类必填）

```json
{
  "schema": "changes/v1",
  "changes": [
    {
      "id": "C0001",
      "request": "对应的变更请求编号/描述",
      "action": "verify|merge|revise|add|flag",
      "target_term_id": "T0001",
      "merged_into": "合并去向 term id（merge 时必填）",
      "before": {"zh": "", "en": "", "evidence_ids": []},
      "after": {"zh": "", "en": "", "evidence_ids": []},
      "reason": "变更依据"
    }
  ]
}
```

## run-log.json

```json
{
  "schema": "run-log/v1",
  "domain": "领域声明（冻结）",
  "case": "C01|C02|C03",
  "inputs": ["公开输入路径"],
  "execution": {
    "model": "",
    "tools": [],
    "steps": 0,
    "budget": "每案例最多 40 步 / 20 分钟",
    "network": "offline|online"
  },
  "raw_outputs": ["原始输出路径"],
  "revisions": [{"file": "", "reason": "", "by": ""}],
  "unfinished": [],
  "started_at": "ISO8601",
  "finished_at": "ISO8601"
}
```

## summary.md

人类可读，至少包含：领域声明、收录条数、待补证条数、拒绝条数、核验结论、局限与未完成项。

## 校验规则（validate.py 实现）

1. 七个文件都存在且 JSON 可解析。
2. `terms[].id` 唯一；`evidence[].id` 唯一；`sources[].id` 唯一。
3. 每条 `terms[].evidence_ids` 都能在 evidence 中找到，且 evidence 的 `term_ids` 反向含该 term id。
4. 每条 `evidence[].source_id` 都能在 sources 中找到。
5. `status` / `availability` 取值合法。
6. merge 类 change 必须有 `merged_into`。
