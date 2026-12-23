#!/usr/bin/env python3
"""扫描研究代码，提示可能符合召回条件的位置。用法: python check.py <文件夹>
命中只表示"代码条件吻合，需要人工核对"，不表示结果有错；没有命中也不表示安全。"""
import ast, json, re, sys
from pathlib import Path
import yaml

HERE = Path(__file__).parent
SKIP = {'.git', 'node_modules', 'renv', '.venv', 'site-packages'}

# ---------- 版本 ----------
def ver(s): return tuple(int(x) for x in re.findall(r'\d+', s)[:4])
def cmp(a, b):
    n = max(len(a), len(b)); a += (0,)*(n-len(a)); b += (0,)*(n-len(b)); return (a > b)-(a < b)
def in_range(v, spec):
    for part in spec.split(','):
        m = re.fullmatch(r'\s*(>=|<=|==|<|>)\s*([\d.]+)\s*', part)
        if not m: return True                       # 非版本号描述，无法排除
        c = cmp(ver(v), ver(m[2]))
        if not {'>=': c >= 0, '<=': c <= 0, '==': c == 0, '<': c < 0, '>': c > 0}[m[1]]: return False
    return True
def pinned(root):
    out = {}
    for f in files(root, {'.lock', '.txt', '.yml', '.yaml'}):
        t = f.read_text(errors='replace')
        if f.name == 'renv.lock':
            try: out.update({k: p.get('Version', '') for k, p in json.loads(t).get('Packages', {}).items()})
            except ValueError: pass
        elif re.match(r'(requirements.*\.txt|environment.*\.ya?ml)$', f.name):
            for m in re.finditer(r'^[\s-]*([A-Za-z][\w.-]*)\s*={1,2}\s*([\d.]+)', t, re.M):
                out['torch' if m[1].lower() == 'pytorch' else m[1]] = m[2]
    return out
def files(root, suffixes):
    root = Path(root)
    it = [root] if root.is_file() else sorted(root.rglob('*'))
    for f in it:
        if f.is_file() and f.suffix in suffixes and not SKIP & set(f.relative_to(root).parts): yield f

# ---------- R：去掉注释后按括号取出调用 ----------
def r_strip(t):
    return re.sub(r'''("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|#[^\n]*''', lambda m: m[1] or '', t)
def r_split(body):
    args, cur, depth, q = [], '', 0, None
    i = 0
    while i < len(body):
        c = body[i]
        if q:
            cur += c
            if c == '\\': i += 1; cur += body[i:i+1]
            elif c == q: q = None
        elif c in '"\'': q = c; cur += c
        elif c == ',' and depth == 0: args.append(cur); cur = ''
        else:
            depth += (c in '([{') - (c in ')]}')
            if depth < 0: break
            cur += c
        i += 1
    if cur.strip(): args.append(cur)
    named = {}
    for a in args:
        m = re.match(r'\s*([\w.]+)\s*=(?!=)\s*(.*)', a, re.S)
        if m: named[m[1]] = m[2].strip().replace("'", '"')
    return named
def r_calls(text, fn):
    for m in re.finditer(r'(?:([\w.]+)::)?(?<![\w.])' + re.escape(fn) + r'\s*\(', text):
        yield text.count('\n', 0, m.start())+1, m[1], r_split(text[m.end():])
def r_text(f):
    t = f.read_text(errors='replace')
    if f.suffix.lower() in ('.rmd', '.qmd'):         # 只保留代码块，行号不变
        keep, on = [], False
        for l in t.split('\n'):
            if re.match(r'\s*```', l): on = bool(re.match(r'\s*```\{r', l, re.I)) and not on; keep.append('')
            else: keep.append(l if on else '')
        t = '\n'.join(keep)
    return r_strip(t)
def r_call(d, root, version):
    for f in files(root, {'.R', '.r', '.Rmd', '.qmd'}):
        t = r_text(f)
        if any(re.search(p, t) for p in d.get('file_none', [])): continue
        loaded = any(re.search(r'(library|require)\s*\(\s*["\']?%s\b' % n, t) for n in d['namespaces'])
        for line, ns, args in r_calls(t, d['function']):
            if re.search(r'%s\s*<-\s*function' % re.escape(d['function']), t): continue
            if ns and ns not in d['namespaces']: continue
            note = '' if ns or loaded else '文件中未见加载语句'
            def ok(c):
                if c['arg'] in args:
                    v = args[c['arg']]
                    return True if v in c['is'] else (None if re.match(r'[A-Za-z.]', v) and v not in ('TRUE','FALSE','T','F') else False)
                if c.get('if_missing') == 'match_if_version':
                    return in_range(version, c['version']) if version else False
                return False
            allr = [ok(c) for c in d.get('all', [])]
            if False in allr or any(ok(c) for c in d.get('none', [])): continue
            if None in allr: note = (note + '；' if note else '') + '参数是变量，需人工查看'
            yield f, line, note

# ---------- Python ----------
def py_trees(root):
    for f in files(root, {'.py'}):
        try: yield f, ast.parse(f.read_text(errors='replace'))
        except SyntaxError: yield f, None
def dotted(n):
    if isinstance(n, ast.Name): return n.id
    if isinstance(n, ast.Attribute): return dotted(n.value) + '.' + n.attr
    return ''
def py_function_without(d, root, version):
    for f, tree in py_trees(root):
        if tree is None:                              # Python 2 旧脚本：退回文本匹配
            t = f.read_text(errors='replace')
            m = re.search(r'^([ \t]*)def\s+%s\b.*?(?=^\1\S|\Z)' % d['function'], t, re.M | re.S)
            if m and not re.search(r'\b(%s)\s*\(' % '|'.join(d['calls']), re.sub(r'#.*', '', m[0])):
                yield f, t.count('\n', 0, m.start())+1, 'Python 2 语法，按文本匹配'
            continue
        for n in ast.walk(tree):
            if isinstance(n, ast.FunctionDef) and n.name == d['function']:
                used = {dotted(c.func).split('.')[-1] for c in ast.walk(n) if isinstance(c, ast.Call)}
                if not used & set(d['calls']): yield f, n.lineno, ''
def py_torch_numpy_worker(d, root, version):
    sets, loaders = [], []
    for f, tree in py_trees(root):
        if tree is None: continue
        for n in ast.walk(tree):
            if isinstance(n, ast.ClassDef) and any('Dataset' in dotted(b) for b in n.bases):
                for g in n.body:
                    if isinstance(g, ast.FunctionDef) and g.name == '__getitem__':
                        for c in ast.walk(g):
                            if isinstance(c, ast.Call) and re.match(r'(np|numpy)\.random\.', dotted(c.func)):
                                sets.append((f, c.lineno)); break
            if isinstance(n, ast.Call) and dotted(n.func).split('.')[-1] == 'DataLoader':
                kw = {k.arg: k.value for k in n.keywords}
                nw = kw.get('num_workers')
                if nw is not None and not (isinstance(nw, ast.Constant) and nw.value == 0) and 'worker_init_fn' not in kw:
                    loaders.append(f'{f.name}:{n.lineno}')
    if loaders:
        for f, line in sets: yield f, line, 'DataLoader 位于 ' + ', '.join(loaders[:3])
def py_cds_request(d, root, version):
    def lits(n): return [str(c.value) for c in ast.walk(n) if isinstance(c, ast.Constant)]
    for f, tree in py_trees(root):
        if tree is None: continue
        for n in ast.walk(tree):
            if not (isinstance(n, ast.Call) and dotted(n.func).endswith('retrieve') and len(n.args) > 1): continue
            if not any(re.search(d['dataset'], s) for s in lits(n.args[0])) or not isinstance(n.args[1], ast.Dict): continue
            req = {k.value: v for k, v in zip(n.args[1].keys, n.args[1].values) if isinstance(k, ast.Constant)}
            yrs = [int(s) for s in lits(req['year'])  if s.isdigit()] if 'year' in req else []
            hpa = [int(s) for s in lits(req['pressure_level']) if s.isdigit()] if 'pressure_level' in req else []
            dyn = [k for k in ('year', 'pressure_level') if k not in req or any(isinstance(x, (ast.Name, ast.Call)) for x in ast.walk(req[k]))]
            if ('year' in dyn or any(d['years'][0] <= y <= d['years'][1] for y in yrs)) and \
               ('pressure_level' in dyn or any(h <= d['max_hpa'] for h in hpa)):
                yield f, n.lineno, ('无法从代码确定: ' + ', '.join(dyn)) if dyn else ''

RULES = {k: globals()[k] for k in ('r_call', 'py_function_without', 'py_torch_numpy_worker', 'py_cds_request')}

def scan(root):
    pins, hits = pinned(root), []
    for p in sorted((HERE/'entries').glob('*.yaml')):
        e = yaml.safe_load(p.read_text(encoding='utf8'))
        a = e['affected']; v = pins.get(a['package'])
        if v and not in_range(v, a['versions']): continue
        for f, line, note in RULES[e['detect']['rule']](e['detect'], root, v):
            hits.append({'id': e['id'], 'title': e['title'], 'file': str(f), 'line': line,
                         'version': v or '未知', 'note': note, 'data_condition': e['trigger']['data'],
                         'self_check': e['self_check'], 'evidence': e['evidence']['level']})
    return hits

if __name__ == '__main__':
    if len(sys.argv) != 2 or not Path(sys.argv[1]).exists(): sys.exit(__doc__)
    hits = scan(sys.argv[1])
    for h in hits:
        print(f"[需核对] {h['title']}\n  位置: {h['file']}:{h['line']}  版本: {h['version']}" + (f"\n  备注: {h['note']}" if h['note'] else ''))
        print('  还需满足: ' + h['data_condition']); print('  自查: ' + h['self_check'][0] + '\n')
    print(f'共 {len(hits)} 处需要核对。没有命中不代表没有问题。')
