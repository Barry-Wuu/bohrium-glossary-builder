#!/usr/bin/env python3.11
"""初始化一个案例的输出目录：从 templates/ 复制七个空文件，并预填领域声明。"""
import argparse, json, os, shutil, datetime, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TPL = os.path.join(ROOT, 'templates')

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', required=True, help='输出目录，如 C02')
    ap.add_argument('--domain', default='', help='领域声明（写入 run-log.json / terms.json）')
    ap.add_argument('--case', default='', choices=['', 'C01', 'C02', 'C03'])
    ap.add_argument('--force', action='store_true', help='目录非空也继续（会覆盖模板文件）')
    a = ap.parse_args()

    out = a.out if os.path.isabs(a.out) else os.path.join(ROOT, a.out)
    if os.path.exists(out) and os.listdir(out) and not a.force:
        print(f'ERROR: 目录非空：{out}（加 --force 覆盖模板文件）', file=sys.stderr)
        sys.exit(1)
    os.makedirs(out, exist_ok=True)

    copied = []
    for name in sorted(os.listdir(TPL)):
        src = os.path.join(TPL, name)
        if not os.path.isfile(src):
            continue
        dst = os.path.join(out, name)
        shutil.copyfile(src, dst)
        copied.append(name)

    now = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
    rl_path = os.path.join(out, 'run-log.json')
    with open(rl_path, encoding='utf-8') as f:
        rl = json.load(f)
    rl['domain'] = a.domain
    rl['case'] = a.case
    rl['started_at'] = now
    with open(rl_path, 'w', encoding='utf-8') as f:
        json.dump(rl, f, ensure_ascii=False, indent=2)

    t_path = os.path.join(out, 'terms.json')
    with open(t_path, encoding='utf-8') as f:
        t = json.load(f)
    t['domain'] = a.domain
    t['case'] = a.case
    with open(t_path, 'w', encoding='utf-8') as f:
        json.dump(t, f, ensure_ascii=False, indent=2)

    print(json.dumps({'ok': True, 'out': out, 'domain': a.domain, 'case': a.case,
                      'files': copied, 'started_at': now}, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
