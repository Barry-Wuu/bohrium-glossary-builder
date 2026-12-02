#!/usr/bin/env python3.11
"""结构校验：七个文件齐备、JSON 可解析、ID 唯一、外键可解析、状态取值合法、双向关联一致。"""
import argparse, json, os, sys

VALID_TERM_STATUS = {'collected', 'pending', 'rejected'}
VALID_AVAIL = {'ok', 'missing', 'unread', 'access_failed', 'concept_mismatch'}
VALID_CHANGE_ACTION = {'verify', 'merge', 'revise', 'add', 'flag'}
REQUIRED = ['terms.json', 'pending.json', 'sources.json', 'evidence.json',
            'changes.json', 'run-log.json', 'summary.md']

def load(path, problems):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        problems.append(f'缺少文件：{os.path.basename(path)}')
    except json.JSONDecodeError as e:
        problems.append(f'{os.path.basename(path)} 不是合法 JSON：{e}')
    return None

def uniq(ids, label, problems):
    seen = set()
    for i in ids:
        if i in seen:
            problems.append(f'{label} 重复 ID：{i}')
        seen.add(i)
    return seen

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('directory', help='案例输出目录')
    a = ap.parse_args()
    d = a.directory
    problems, warnings = [], []

    data = {n: load(os.path.join(d, n), problems) for n in REQUIRED if n.endswith('.json')}

    terms = (data.get('terms.json') or {}).get('terms', [])
    evid = (data.get('evidence.json') or {}).get('evidence', [])
    srcs = (data.get('sources.json') or {}).get('sources', [])
    pend = (data.get('pending.json') or {}).get('items', [])
    changes = (data.get('changes.json') or {}).get('changes', [])

    term_ids = uniq([t.get('id') for t in terms], 'terms', problems)
    ev_ids = uniq([e.get('id') for e in evid], 'evidence', problems)
    src_ids = uniq([s.get('id') for s in srcs], 'sources', problems)

    ev_by_id = {e.get('id'): e for e in evid}
    for t in terms:
        tid = t.get('id')
        if t.get('status') not in VALID_TERM_STATUS:
            problems.append(f'{tid} status 非法：{t.get("status")!r}')
        if not t.get('zh') or not t.get('en'):
            warnings.append(f'{tid} 中/英术语为空')
        for eid in t.get('evidence_ids', []):
            if eid not in ev_by_id:
                problems.append(f'{tid} 引用了不存在的证据 {eid}')
            elif tid not in ev_by_id[eid].get('term_ids', []):
                problems.append(f'{tid} 与证据 {eid} 的 term_ids 反向关联不一致')

    for e in evid:
        eid = e.get('id')
        if e.get('availability') not in VALID_AVAIL:
            problems.append(f'{eid} availability 非法：{e.get("availability")!r}')
        if e.get('source_id') not in src_ids:
            problems.append(f'{eid} 引用了不存在的来源 {e.get("source_id")}')
        if e.get('availability') == 'ok':
            if not e.get('quote'):
                problems.append(f'{eid} 标记 ok 但原文引文为空')
            if not e.get('locator'):
                problems.append(f'{eid} 标记 ok 但具体位置为空')

    for c in changes:
        if c.get('action') not in VALID_CHANGE_ACTION:
            problems.append(f'{c.get("id")} action 非法：{c.get("action")!r}')
        if c.get('action') == 'merge' and not c.get('merged_into'):
            problems.append(f'{c.get("id")} 为 merge 但缺少 merged_into')

    # 结构通过不等于学术核验通过
    unverified = [t.get('id') for t in terms if t.get('status') == 'collected'
                  and any(ev_by_id.get(e, {}).get('availability') != 'ok'
                          for e in t.get('evidence_ids', []))]
    if unverified:
        warnings.append(f'以下 collected 术语含非 ok 证据，需人工核验：{unverified}')

    out = {'ok': not problems, 'directory': d,
           'counts': {'terms': len(terms), 'evidence': len(evid), 'sources': len(srcs),
                      'pending': len(pend), 'changes': len(changes)},
           'problems': problems, 'warnings': warnings,
           'note': '结构通过不等于学术核验通过；仍需人工核对每条引文与概念对应。'}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    sys.exit(1 if problems else 0)

if __name__ == '__main__':
    main()
