#!/usr/bin/env python3
"""Scan research code for places that may match a recall entry. Usage: python check.py <folder>
A hit only means "the code pattern matches, please review". It does not mean a result is wrong, and no hit does not mean the code is safe."""
import ast, csv, io, json, re, sys, warnings, zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
import yaml
warnings.filterwarnings('ignore', category=SyntaxWarning)   # syntax warnings raised by the scanned code itself

HERE = Path(__file__).parent
SKIP = {'.git', 'node_modules', 'renv', '.venv', 'site-packages'}

# ---------- Versions ----------
def ver(s): return tuple(int(x) for x in re.findall(r'\d+', s)[:4])
def cmp(a, b):
    n = max(len(a), len(b)); a += (0,)*(n-len(a)); b += (0,)*(n-len(b)); return (a > b)-(a < b)
def in_range(v, spec):
    for part in spec.split(','):
        m = re.fullmatch(r'\s*(>=|<=|==|<|>)\s*([\d.]+)\s*', part)
        if not m: return True                       # not a version number, so it cannot be ruled out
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

# ---------- R: strip comments, then extract calls by matching brackets ----------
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
    if f.suffix.lower() in ('.rmd', '.qmd'):         # keep code chunks only; line numbers stay the same
        keep, on = [], False
        for l in t.split('\n'):
            if re.match(r'\s*```', l): on = bool(re.match(r'\s*```\{r', l, re.I)) and not on; keep.append('')
            else: keep.append(l if on else '')
        t = '\n'.join(keep)
    return r_strip(t)
def r_literals(t, var):
    """If every assignment to the variable in this file is a string constant (if/else allowed), return those constants; otherwise None."""
    vals = set()
    rhs = re.findall(r'(?<![\w.$])%s\s*(?:<-|=(?!=))\s*([^\n]+)' % re.escape(var), t)
    for x in rhs:
        x = re.sub(r'\bif\s*\([^()]*\)|\belse\b', ' ', x).replace("'", '"')
        if re.sub(r'"[^"]*"|\s', '', x): return None
        vals |= set(re.findall(r'"[^"]*"', x))
    return vals or None
def r_call(d, root, version):
    for f in files(root, {'.R', '.r', '.Rmd', '.qmd'}):
        t = r_text(f)
        if any(re.search(p, t) for p in d.get('file_none', [])): continue
        loaded = any(re.search(r'(library|require)\s*\(\s*["\']?%s\b' % n, t) for n in d['namespaces'])
        for line, ns, args in r_calls(t, d['function']):
            if re.search(r'%s\s*<-\s*function' % re.escape(d['function']), t): continue
            if ns and ns not in d['namespaces']: continue
            note = '' if ns or loaded else 'package not loaded in this file'
            def ok(c):
                if c['arg'] in args:
                    v = args[c['arg']]
                    return True if v in c['is'] else (None if re.match(r'[A-Za-z.]', v) and v not in ('TRUE','FALSE','T','F') else False)
                if c.get('if_missing') == 'match_if_version':
                    return in_range(version, c['version']) if version else False
                return False
            def excluded(c):                             # also exclude when the variable can only take excluded or irrelevant values
                r = ok(c); lits = r_literals(t, args[c['arg']]) if r is None else None
                return not lits & set(c['affected']) if lits and 'affected' in c else r
            allr, nonr = [ok(c) for c in d.get('all', [])], [excluded(c) for c in d.get('none', [])]
            if False in allr or True in nonr: continue
            if None in allr + nonr: note = (note + '; ' if note else '') + 'argument is a variable, review by hand'
            low = None
            if 'min_replicates' in d:
                n = replicates(root, t)
                if n is None: note = (note + '; ' if note else '') + 'replicate count could not be read'
                else:
                    note = (note + '; ' if note else '') + f'at most {n} replicates per design cell'
                    low = n < d['min_replicates']
            yield f, line, note, bool(low)

# ---------- DESeq2 replicate counts ----------
def norm(x): return re.sub(r'\W+|_+', '_', str(x).strip().strip('"').lower()).strip('_')
def xlsx_rows(f):
    """Read the first worksheet, standard library only."""
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    with zipfile.ZipFile(f) as z:
        names = z.namelist()
        text = lambda n: ''.join(t.text or '' for t in n.iter(ns+'t'))
        shared = [text(n) for n in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(ns+'si')] if 'xl/sharedStrings.xml' in names else []
        sheet = sorted(n for n in names if re.fullmatch(r'xl/worksheets/sheet\d+\.xml', n))[0]
        for row in ET.fromstring(z.read(sheet)).iter(ns+'row'):
            out = {}
            for i, c in enumerate(row.iter(ns+'c')):
                col = re.match(r'[A-Z]+', c.get('r', '')); v = c.find(ns+'v')
                key = sum((ord(ch)-64) * 26**k for k, ch in enumerate(reversed(col[0])))-1 if col else i
                out[key] = shared[int(v.text)] if c.get('t') == 's' else text(c) if c.get('t') == 'inlineStr' else (v.text if v is not None else '')
            yield [out.get(k, '') for k in range(max(out)+1)] if out else []
def table(f):
    """Return (normalised column names, rows), or None if the file does not look like a sample sheet."""
    try:
        if f.stat().st_size > 1e6: return None
        if f.suffix.lower() == '.xlsx': rows = list(xlsx_rows(f))
        else:
            t = f.read_text(encoding='utf-8-sig', errors='replace')
            rows = list(csv.reader(io.StringIO(t), delimiter='\t' if '\t' in t.split('\n')[0] else ',' if ',' in t.split('\n')[0] else ';'))
        rows = [x for x in rows if any(str(c).strip() for c in x)]
        if not 3 <= len(rows) <= 1001: return None
        return [norm(c) for c in rows[0]], rows[1:]
    except Exception: return None
def replicates(root, t):
    """Upper bound on replicates per cell over all DESeq2 designs in the file; None if any design cannot be resolved.
    DESeq2 treats samples with identical design-matrix rows as one cell. Subsetting only removes samples, so counting over the whole sheet gives an upper bound."""
    designs = re.findall(r'(?:design(?:\s*\([^)]*\))?\s*(?:=|<-)\s*|DESeqDataSet\w*\s*\([^~]*?)~\s*([\w.\s+:*]+)', t)
    if not designs: return None
    tabs = [x for f in files(root, {'.csv', '.tsv', '.txt', '.xlsx'}) if len(f.name) > 5 and f.name in t for x in [table(f)] if x]
    best, src = 0, ''
    for d in designs:
        vs = {norm(v) for v in re.findall(r'[A-Za-z.][\w.]*', d)}
        if not vs: return None
        found = []
        for head, rows in tabs:
            if vs <= set(head):
                ix = [head.index(v) for v in sorted(vs)]
                found.append(max(Counter(tuple(str(x[i]).strip() if i < len(x) else '' for i in ix) for x in rows).values()))
        if not found:                                    # written out in the code: group = factor(rep(c("A","B"), each = 6))
            for v in vs:
                m = re.findall(r'\b%s\s*(?:=|<-)\s*(?:factor\s*\(\s*)?rep\s*\(\s*c\s*\([^()]*\)\s*,\s*each\s*=\s*(\d+)\s*\)' % re.escape(v), t, re.I)
                n = len(re.findall(r'\b%s\s*(?:=(?!=)|<-)' % re.escape(v), t, re.I))
                if m and len(m) == n: found.append(max(map(int, m)))   # every assignment to this variable states its counts
        if not found: return None
        best = max(best, max(found))
    return best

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
        if tree is None:                              # old Python 2 script: fall back to text matching
            t = f.read_text(errors='replace')
            m = re.search(r'^([ \t]*)def\s+%s\b.*?(?=^\1\S|\Z)' % d['function'], t, re.M | re.S)
            if m and not re.search(r'\b(%s)\s*\(' % '|'.join(d['calls']), re.sub(r'#.*', '', m[0])):
                yield f, t.count('\n', 0, m.start())+1, 'Python 2 syntax, matched as text'
            continue
        for n in ast.walk(tree):
            if isinstance(n, ast.FunctionDef) and n.name == d['function']:
                used = {dotted(c.func).split('.')[-1] for c in ast.walk(n) if isinstance(c, ast.Call)}
                if not used & set(d['calls']): yield f, n.lineno, ''
def np_random(node):
    return any(isinstance(c, ast.Call) and re.match(r'(np|numpy)\.random\.(?!seed|RandomState|default_rng)', dotted(c.func))
               for c in ast.walk(node))
def random_via(fn, methods, funcs, transforms, depth=2):
    """Does __getitem__ use np.random, directly or through a helper in the project? Return a note, or None if not."""
    if np_random(fn): return ''
    for c in ast.walk(fn):
        if not isinstance(c, ast.Call): continue
        name = dotted(c.func)
        own = name.startswith('self.') and name.count('.') == 1
        target = methods.get(name[5:]) if own else funcs.get(name) if '.' not in name else None
        if target is not None and target is not fn and depth and random_via(target, methods, funcs, transforms, depth-1) is not None:
            return f'via {name}()'
        if own and target is None and transforms and re.search('aug|transform', name, re.I):
            return f'possibly via a transform in {name} ({transforms[0]}), review by hand'
    return None
def py_torch_numpy_worker(d, root, version):
    trees = [(f, t) for f, t in py_trees(root) if t is not None]
    defs = [(f, n) for f, t in trees for n in t.body if isinstance(n, ast.FunctionDef)]
    names = {f: {x.id for x in ast.walk(t) if isinstance(x, ast.Name)} for f, t in trees}
    imports = {f: {a.name for x in ast.walk(t) if isinstance(x, ast.ImportFrom) for a in x.names} for f, t in trees}
    classes = [(f, n) for f, t in trees for n in ast.walk(t) if isinstance(n, ast.ClassDef)]
    rand_calls = [n.name for _, n in classes for g in n.body
                  if isinstance(g, ast.FunctionDef) and g.name == '__call__' and np_random(g)]
    loaders = []
    for f, tree in trees:
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and re.search('loader$', dotted(n.func), re.I):   # includes aliases such as loader = DataLoader
                kw = {k.arg: k.value for k in n.keywords}
                nw = kw.get('num_workers')
                if nw is not None and not (isinstance(nw, ast.Constant) and nw.value == 0) and 'worker_init_fn' not in kw:
                    loaders.append(f'{f.name}:{n.lineno}')
    if not loaders: return
    seen = ''
    for f, n in classes:
        if not any('Dataset' in dotted(b) for b in n.bases): continue
        methods = {g.name: g for g in n.body if isinstance(g, ast.FunctionDef)}
        if '__getitem__' not in methods: continue
        funcs = {g.name: g for h, g in defs if g.name in imports[f]}      # only follow functions defined in this file or explicitly imported
        funcs.update({g.name: g for h, g in defs if h == f})
        transforms = [x for x in rand_calls if any({x, n.name} <= u for u in names.values())]   # must be used in the same file as this Dataset
        via = random_via(methods['__getitem__'], methods, funcs, transforms)
        if via is not None:
            seen += via
            yield f, methods['__getitem__'].lineno, 'DataLoader at ' + ', '.join(loaders[:3]) + ('; ' + via if via else '')
    # built-in dataset (e.g. torchvision) plus a custom transform: triggers without a custom Dataset
    used = {dotted(c.func).split('.')[-1] for _, t in trees for n in ast.walk(t) if isinstance(n, ast.Call)
            for c in ast.walk(n) if isinstance(c, ast.Call) and c is not n
            and (dotted(n.func).split('.')[-1] == 'Compose' or any(re.search('transform', k.arg or '') and c in ast.walk(k.value) for k in n.keywords))}
    builtin = any(isinstance(n, ast.Call) and re.search(r'(^|\.)datasets\.\w+$', dotted(n.func)) for _, t in trees for n in ast.walk(t))
    for f, n in classes:
        if builtin and n.name in rand_calls and n.name in used and n.name not in seen:
            yield f, n.lineno, 'DataLoader at ' + ', '.join(loaders[:3]) + f'; transform {n.name} may be used with a built-in dataset, review by hand'
def py_cds_request(d, root, version):
    def lits(n): return [str(c.value) for c in ast.walk(n) if isinstance(c, ast.Constant)]
    for f, tree in py_trees(root):
        if tree is None: continue
        for n in ast.walk(tree):
            if not (isinstance(n, ast.Call) and dotted(n.func).endswith('retrieve') and len(n.args) > 1): continue
            if not isinstance(n.args[1], ast.Dict) and any(re.search(d['dataset'], s) for s in lits(tree)):
                yield f, n.lineno, 'request is passed in as a variable; review years and pressure levels by hand'; continue
            if not any(re.search(d['dataset'], s) for s in lits(n.args[0])) or not isinstance(n.args[1], ast.Dict): continue
            req = {k.value: v for k, v in zip(n.args[1].keys, n.args[1].values) if isinstance(k, ast.Constant)}
            yrs = [int(s) for s in lits(req['year'])  if s.isdigit()] if 'year' in req else []
            hpa = [int(s) for s in lits(req['pressure_level']) if s.isdigit()] if 'pressure_level' in req else []
            dyn = [k for k in ('year', 'pressure_level') if k not in req or any(isinstance(x, (ast.Name, ast.Call)) for x in ast.walk(req[k]))]
            if ('year' in dyn or any(d['years'][0] <= y <= d['years'][1] for y in yrs)) and \
               ('pressure_level' in dyn or any(h <= d['max_hpa'] for h in hpa)):
                yield f, n.lineno, ('cannot be determined from the code: ' + ', '.join(dyn)) if dyn else ''

RULES = {k: globals()[k] for k in ('r_call', 'py_function_without', 'py_torch_numpy_worker', 'py_cds_request')}

def scan(root):
    pins, hits = pinned(root), []
    for p in sorted((HERE/'entries').glob('*.yaml')):
        e = yaml.safe_load(p.read_text(encoding='utf8'))
        a = e['affected']; v = pins.get(a['package'])
        if v and not in_range(v, a['versions']): continue
        for f, line, note, *low in RULES[e['detect']['rule']](e['detect'], root, v):
            hits.append({'id': e['id'], 'title': e['title'], 'file': str(f), 'line': line,
                         'version': v or 'unknown', 'note': note, 'unlikely': bool(low and low[0]), 'data_condition': e['trigger']['data'],
                         'self_check': e['self_check'], 'evidence': e['evidence']['level']})
    return hits

if __name__ == '__main__':
    if len(sys.argv) != 2 or not Path(sys.argv[1]).exists(): sys.exit(__doc__)
    hits = scan(sys.argv[1])
    for h in sorted(hits, key=lambda h: h['unlikely']):
        print(f"[{'code matches, but data condition not met' if h['unlikely'] else 'review'}] {h['title']}\n  location: {h['file']}:{h['line']}  version: {h['version']}" + (f"\n  note: {h['note']}" if h['note'] else ''))
        print('  also required: ' + h['data_condition']); print('  self-check: ' + h['self_check'][0] + '\n')
    low = sum(h['unlikely'] for h in hits)
    print(f'{len(hits)-low} location(s) to review; {low} more cannot trigger given the replicate counts found. No hits does not mean no problems.')
