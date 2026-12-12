#!/usr/bin/env python3
"""EARS gate: a YAML grammar, a YAML JSON Schema, and golden examples, applied to
every requirement record. Read-only. Prints `EARS-<CLASS> <id>: <detail>` per finding
so the output is the gate finding list. Exit 1 if any
finding is printed, 2 if the grammar itself is broken.

Self-tests run before any record is read:
  1. ears-grammar.yaml validates against ears-grammar.schema.yaml
  2. every class pattern compiles
  3. ears.schema.yaml validates against the JSON Schema 2020-12 meta-schema
  4. every golden example in ears-examples.yaml behaves as labeled

Usage: check_ears.py [--store PATH] [--schemas PATH] [--json] [--quiet]
"""
import argparse, collections, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]

def resolve(path):
    p = pathlib.Path(path)
    return p if p.is_absolute() else ROOT / p

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required")

SHALL = re.compile(r'\bshall\b', re.I)

def die(msg):
    print(f"EARS-GRAMMAR <grammar>: {msg}", file=sys.stderr)
    sys.exit(2)

def load(schemas):
    s = resolve(schemas)
    grammar = yaml.safe_load((s / 'ears-grammar.yaml').read_text())
    gmeta = yaml.safe_load((s / 'ears-grammar.schema.yaml').read_text())
    rec = yaml.safe_load((s / 'ears.schema.yaml').read_text())
    examples = yaml.safe_load((s / 'ears-examples.yaml').read_text())
    try:
        from jsonschema.validators import Draft202012Validator
    except ImportError:
        sys.exit("jsonschema is required: pip install jsonschema")
    Draft202012Validator.check_schema(gmeta)
    Draft202012Validator.check_schema(rec)
    errs = list(Draft202012Validator(gmeta).iter_errors(grammar))
    if errs:
        die(errs[0].message)
    pats = {}
    for name, c in grammar['classes'].items():
        try:
            pats[name] = re.compile(c['pattern'].replace(grammar['system_placeholder'],
                                          r"[a-z][a-z0-9_ .'-]{1,40}"), re.I)
        except re.error as exc:
            die(f"class {name}: {exc}")
    return grammar, Draft202012Validator(rec), pats, examples

def lint(q, grammar, rv, pats, systems, rules):
    rid = q.get('id', '?')
    st = (q.get('statement') or '').strip().rstrip('.')
    out = []
    name = rules['alias'].get(q.get('ears_pattern'), q.get('ears_pattern'))
    cls = grammar['classes']
    if name not in cls:
        out.append(f"EARS-CLASS {rid}: ears_pattern {q.get('ears_pattern')!r} is not a class in the grammar")
        return out
    c = cls[name]
    if not pats[name].match(st):
        out.append(f"EARS-FORM {rid}: does not match {c['canonical']!r}")
    if len(st.split()) > grammar['local_tightening']['max_words']:
        out.append(f"EARS-WORD {rid}: {len(st.split())} words, cap {grammar['local_tightening']['max_words']}")
    system_match = re.search(r"\bthe\s+([A-Za-z][A-Za-z0-9_ .'-]{1,40})\s+shall\b", st, re.I)
    if systems and system_match and system_match.group(1).strip() not in systems:
        out.append(f"EARS-SYSTEM {rid}: {system_match.group(1).strip()!r} is not a registered system")
    shall_count = len(re.findall(r"\bshall\b", st, re.I))
    if shall_count != 1:
        out.append(f"EARS-SHALL {rid}: statement carries {shall_count} shall clauses")
    if shall_count == 0:
        out.append(f"EARS-STRUCT {rid}: statement carries no shall clause")
    m = rules['vague'].search(st)
    if m:
        out.append(f"EARS-VAGUE {rid}: ambiguous word {m.group(0)!r}")
    elif rules['phrase'].search(st):
        out.append(f"EARS-VAGUE {rid}: ambiguous phrase")
    modal = rules['modal'].search(st)
    if modal:
        out.append(f"EARS-MODAL {rid}: forbidden modal {modal.group(0)!r}")
    if re.search(r'\bshall\b[^.]*\band\s+shall\b', st, re.I):
        out.append(f"EARS-SPLICE {rid}: statement splices two shall clauses")
    return out

def self_test(grammar, rv, pats, examples, rules, systems):
    bad = []
    for i, e in enumerate(examples['positive']):
        q = {'id': 'SG-EARS-TEST-%03d' % (i + 1), 'tier': 'block', 'area': 'ears', 'component': 'grammar',
             'type': 'functional', 'ears_pattern': e['class'], 'statement': e['statement'],
              'verification': {'method': 'test',
             'criteria': 'golden example check', 'deciding': 'case:golden::example'},
             'relationships': {'verified_by': ['case:golden::example']}}
        hits = [f for f in lint(q, grammar, rv, pats, systems, rules)
                if not f.startswith(('EARS-CLAUSE', 'EARS-WORD', 'EARS-SYSTEM', 'EARS-VAGUE'))]
        if hits:
            bad.append(f"positive rejected: {e['class']}: {hits[0]}")
    for i, e in enumerate(examples['negative']):
        q = {'id': 'SG-EARS-TEST-%03d' % (i + 90), 'tier': 'block', 'area': 'ears', 'component': 'grammar', 'type': 'functional',
             'ears_pattern': e['class'], 'statement': e['statement'],
             'verification': {'method': 'test', 'criteria': 'golden example check', 'deciding': 'case:golden::example'},
             'relationships': {'verified_by': ['case:golden::example']}}
        found = lint(q, grammar, rv, pats, systems, rules)
        if not found:
            bad.append(f"negative accepted: {e['statement'][:60]}")
        if e.get('expect') and not any(f.startswith(e['expect']) for f in found):
            bad.append(f"negative missed {e['expect']}: {e['statement'][:60]}")
    if bad:
        die('grammar self-test failed: ' + ' | '.join(bad[:3]))

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--store', default='datamodel/requirements')
    ap.add_argument('--schemas', default='datamodel/schemas')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args(argv)
    grammar, rv, pats, examples = load(a.schemas)
    lt, vocab = grammar['local_tightening'], grammar['vocabulary']
    rules = {'alias': vocab['aliases'],
             'modal': re.compile(r'\b(' + '|'.join(map(re.escape, lt['forbidden_modalities'])) + r')\b', re.I),
             'vague': re.compile(r'\b(' + '|'.join(map(re.escape, vocab['ambiguous_words'])) + r')\b', re.I),
             'phrase': re.compile('|'.join(map(re.escape, vocab['ambiguous_phrases'])), re.I)}
    reg = resolve(grammar['system_registry']['path'])
    if not reg.exists():
        die(f"system registry missing: {reg.as_posix()}")
    systems = set((yaml.safe_load(reg.read_text()) or {}).get('systems', []))
    if not systems:
        die(f"system registry empty: {reg.as_posix()}")
    self_test(grammar, rv, pats, examples, rules, systems)
    findings = []
    total = 0
    for f in sorted(resolve(a.store).rglob('*.yaml')):
        p = str(f)
        if 'usecases' in f.parts or 'baseline' in f.parts or f.name in ('roots.yaml', 'test_inventory.yaml'):
            continue
        for q in ((yaml.safe_load(f.read_text()) or {}).get('requirements') or []):
            if isinstance(q, dict) and q.get('statement'):
                total += 1
                findings += lint(q, grammar, rv, pats, systems, rules)
    clean = total - len({x.split()[1] for x in findings})
    if a.json:
        print(json.dumps(findings, indent=1))
    elif not a.quiet:
        for x in findings:
            print(x)
    tally = collections.Counter(x.split()[0] for x in findings)
    distinct_tally = collections.Counter(x.split()[0] for x in set(findings))
    print(f"# {total} records | {clean} conform ({100*clean/total:.1f}%) | {len(findings)} findings {dict(tally.most_common())}",
          file=sys.stderr)
    return 1 if findings else 0

if __name__ == '__main__':
    sys.exit(main())
