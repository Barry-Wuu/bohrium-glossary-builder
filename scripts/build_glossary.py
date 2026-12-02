#!/usr/bin/env python3.11
"""从 evidence.json 机械生成 terms.json 骨架：每条证据对应一条 status=pending 的术语骨架，等待人工核对概念对应后改为 collected。不做语义判断，不编造术语。"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--case', required=True, help='案例目录名，如 C02')
    ap.add_argument('--out', default=None, help='输出目录（默认与 --case 相同）')
    ap.add_argument('--force', action='store_true', help='覆盖已存在的 terms.json')
    a = ap.parse_args()

    d = a.out or a.case
    d = d if os.path.isabs(d) else os.path.join(ROOT, d)
    ev_path = os.path.join(d, 'evidence.json')
    if not os.path.exists(ev_path):
        print(f'ERROR: 找不到 {ev_path}', file=sys.stderr)
        sys.exit(1)
    t_path = os.path.join(d, 'terms.json')
    if os.path.exists(t_path) and not a.force:
        with open(t_path, encoding='utf-8') as f:
            old = json.load(f)
        if old.get('terms') and any(t.get('zh') or t.get('en') for t in old['terms'] if isinstance(t, dict)):
            print(f'ERROR: {t_path} 已有非空术语，加 --force 覆盖', file=sys.stderr)
            sys.exit(1)

    with open(ev_path, encoding='utf-8') as f:
        ev = json.load(f).get('evidence', [])

    # 按 evidence 的 source_id 分组编号，生成 ID 稳定的骨架
    terms = []
    for i, e in enumerate(ev, 1):
        eid = e.get('id') or f'E{i:04d}'
        terms.append({
            'id': f'T{i:04d}',
            'zh': '',
            'en': '',
            'subdomain': '',
            'definition': '',
            'usage_boundary': '',
            'aliases': {'zh': [], 'en': []},
            'evidence_ids': [eid],
            'status': 'pending',
            'note': f'由 {eid} 机械生成；需核对中英概念对应后改为 collected/rejected',
        })
        if isinstance(e.get('term_ids'), list) and eid:
            e.setdefault('term_ids', [])

    # 回填 evidence 的 term_ids 反向关联
    for e in ev:
        eid = e.get('id')
        linked = [t['id'] for t in terms if eid in t['evidence_ids']]
        e['term_ids'] = sorted(set(e.get('term_ids', []) + linked))

    domain = ''
    rl_path = os.path.join(d, 'run-log.json')
    if os.path.exists(rl_path):
        try:
            with open(rl_path, encoding='utf-8') as f:
                domain = json.load(f).get('domain', '')
        except json.JSONDecodeError:
            pass

    with open(t_path, 'w', encoding='utf-8') as f:
        json.dump({'schema': 'terms/v1', 'domain': domain, 'case': a.case, 'terms': terms},
                  f, ensure_ascii=False, indent=2)
    with open(ev_path, 'w', encoding='utf-8') as f:
        json.dump({'schema': 'evidence/v1', 'evidence': ev}, f, ensure_ascii=False, indent=2)

    print(json.dumps({'ok': True, 'terms_generated': len(terms),
                      'all_status': 'pending', 'note': '骨架已生成；语义对应必须人工核对，脚本不编造术语。'},
                     ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
