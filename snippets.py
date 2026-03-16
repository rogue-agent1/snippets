#!/usr/bin/env python3
"""snippets - Code snippet manager with search and tags."""
import json, argparse, os, sys, time, re

DB = os.path.expanduser('~/.snippets.json')

def load():
    if os.path.exists(DB):
        with open(DB) as f: return json.load(f)
    return {'snippets': [], 'next_id': 1}

def save(data):
    with open(DB, 'w') as f: json.dump(data, f, indent=2)

def main():
    p = argparse.ArgumentParser(description='Code snippet manager')
    sub = p.add_subparsers(dest='cmd')
    
    ad = sub.add_parser('add', help='Add snippet')
    ad.add_argument('title')
    ad.add_argument('-l', '--lang', default='text')
    ad.add_argument('-t', '--tags', nargs='*', default=[])
    ad.add_argument('-c', '--code', help='Code (or reads stdin)')
    ad.add_argument('-f', '--file', help='Read from file')
    
    ls = sub.add_parser('list', help='List snippets')
    ls.add_argument('-l', '--lang', help='Filter by language')
    ls.add_argument('-t', '--tag', help='Filter by tag')
    
    gt = sub.add_parser('get', help='Get snippet by ID')
    gt.add_argument('id', type=int)
    gt.add_argument('--copy', action='store_true', help='Copy to clipboard')
    
    sr = sub.add_parser('search', help='Search snippets')
    sr.add_argument('query')
    
    rm = sub.add_parser('rm', help='Remove snippet')
    rm.add_argument('id', type=int)
    
    tg = sub.add_parser('tags', help='List all tags')
    
    ex = sub.add_parser('export', help='Export all snippets')
    
    args = p.parse_args()
    if not args.cmd: p.print_help(); return
    
    data = load()
    
    if args.cmd == 'add':
        if args.file:
            with open(args.file) as f: code = f.read()
        elif args.code:
            code = args.code
        else:
            code = sys.stdin.read()
        snip = {'id': data['next_id'], 'title': args.title, 'lang': args.lang,
                'tags': args.tags, 'code': code, 'created': time.strftime('%Y-%m-%d %H:%M')}
        data['snippets'].append(snip)
        data['next_id'] += 1
        save(data)
        print(f"Added #{snip['id']}: {args.title} ({args.lang})")
    
    elif args.cmd == 'list':
        items = data['snippets']
        if args.lang: items = [s for s in items if s['lang'] == args.lang]
        if args.tag: items = [s for s in items if args.tag in s.get('tags', [])]
        for s in items:
            tags = ' '.join(f'#{t}' for t in s.get('tags', []))
            lines = s['code'].count('\n') + 1
            print(f"  #{s['id']:<4} [{s['lang']:<8}] {s['title']:<35} {lines}L {tags}")
    
    elif args.cmd == 'get':
        for s in data['snippets']:
            if s['id'] == args.id:
                print(f"# {s['title']} ({s['lang']})")
                print(s['code'])
                if args.copy:
                    import subprocess
                    subprocess.run(['pbcopy'] if sys.platform == 'darwin' else ['xclip', '-selection', 'clipboard'],
                                  input=s['code'].encode())
                    print("\n(copied to clipboard)")
                return
        print(f"Snippet #{args.id} not found")
    
    elif args.cmd == 'search':
        q = args.query.lower()
        for s in data['snippets']:
            if q in s['title'].lower() or q in s['code'].lower() or q in ' '.join(s.get('tags', [])).lower():
                preview = s['code'][:60].replace('\n', ' ')
                print(f"  #{s['id']:<4} [{s['lang']}] {s['title']}")
                print(f"        {preview}...")
    
    elif args.cmd == 'rm':
        data['snippets'] = [s for s in data['snippets'] if s['id'] != args.id]
        save(data)
        print(f"Removed #{args.id}")
    
    elif args.cmd == 'tags':
        tags = {}
        for s in data['snippets']:
            for t in s.get('tags', []): tags[t] = tags.get(t, 0) + 1
        for t, c in sorted(tags.items(), key=lambda x: -x[1]):
            print(f"  #{t:<20} {c}")
    
    elif args.cmd == 'export':
        for s in data['snippets']:
            print(f"## {s['title']} ({s['lang']})")
            print(f"Tags: {', '.join(s.get('tags', []))}")
            print(f"```{s['lang']}\n{s['code']}\n```\n")

if __name__ == '__main__':
    main()
