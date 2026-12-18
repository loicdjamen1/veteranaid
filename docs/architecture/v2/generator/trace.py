"""Traceability check for architecture v2.

Collects every FR, NFR, SR, HD and ADR ID from their source documents, finds
where each appears in the v2 artifacts, writes the table into section 9 of
architecture-v2.md, and exits with an error if any ID appears nowhere.

Usage: python3 docs/architecture/v2/generator/trace.py
"""
import os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
v2 = os.path.dirname(here)
docs = os.path.dirname(os.path.dirname(v2))
read = lambda p: open(p, encoding='utf-8').read()

req = read(os.path.join(docs, 'requirements.md'))
srp = read(os.path.join(docs, 'security', 'security-requirements-proposed.md'))
hld = read(os.path.join(docs, 'architecture', 'hld.md'))
adr = read(os.path.join(docs, 'architecture', 'adr.md'))


def ids(text, prefix, row_only=True):
    pat = rf'^\| ({prefix}-\d+) ' if row_only else rf'\b({prefix}-\d+)\b'
    found = set(re.findall(pat, text, re.M))
    return sorted(found, key=lambda s: int(s.split('-')[1]))


expected = {
    'FR': ids(req, 'FR'),
    'NFR': ids(req, 'NFR'),
    'SR': sorted(set(ids(srp, 'SR', False)) | {f'SR-{i}' for i in range(1, 10)}, key=lambda s: int(s.split('-')[1])),
    'HD': ids(hld, 'HD'),
    'ADR': ids(adr, 'ADR'),
}

arch_path = os.path.join(v2, 'architecture-v2.md')
arch = read(arch_path)
body = arch.split('<!-- TRACE:BEGIN -->')[0]  # never count the generated table itself
sections = re.split(r'^(## \d+\. .+)$', body, flags=re.M)
artifacts = []
for i in range(1, len(sections), 2):
    artifacts.append((sections[i][3:].strip(), sections[i + 1]))
artifacts.append(('flows-v2.md and diagrams', read(os.path.join(v2, 'flows-v2.md')) + read(os.path.join(here, 'pages.py')) + read(os.path.join(here, 'runtime.py'))))


def where(i):
    pat = re.compile(rf'{re.escape(i)}(?!\d)')
    hits = [name.split(' ', 1)[1] if name[0].isdigit() else name for name, text in artifacts if pat.search(text)]
    if not hits:  # ranges such as "HD-1 to HD-6" or "ADR-29 to ADR-34"
        p, n = i.split('-'); n = int(n)
        for name, text in artifacts:
            for a, b in re.findall(rf'{p}-(\d+) to {p}-(\d+)', text):
                if int(a) <= n <= int(b):
                    hits.append(name.split(' ', 1)[1] if name[0].isdigit() else name); break
    return hits


rows, missing = ['| ID | Found in |', '| --- | --- |'], []
for kind, lst in expected.items():
    for i in lst:
        h = where(i)
        if not h: missing.append(i)
        rows.append(f"| {i} | {'; '.join(dict.fromkeys(h)) or '**MISSING**'} |")
summary = ', '.join(f'{k} {len(v)}' for k, v in expected.items())
table = f'Checked: {summary}. Missing: {len(missing)}.\n\n' + '\n'.join(rows)
arch = re.sub(r'<!-- TRACE:BEGIN -->.*<!-- TRACE:END -->', '<!-- TRACE:BEGIN -->\n' + table + '\n<!-- TRACE:END -->', arch, flags=re.S)
open(arch_path, 'w', encoding='utf-8').write(arch)
print(summary, 'missing:', missing)
sys.exit(1 if missing else 0)
