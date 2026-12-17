import sys, os
try:
    import cairosvg
except ImportError:
    cairosvg = None
sys.path.insert(0, os.path.dirname(__file__))
from model import to_svg, to_drawio
from pages import PAGES
out = sys.argv[1]; prev = sys.argv[2] if len(sys.argv) > 2 else None
os.makedirs(out, exist_ok=True)
if prev: os.makedirs(prev, exist_ok=True)
open(os.path.join(out, '..', 'dfd.drawio'), 'w').write(to_drawio(PAGES))
for p in PAGES:
    svg = to_svg(p); name = p.pid.lower()
    open(os.path.join(out, f'{name}.svg'), 'w').write(svg)
    if cairosvg and prev: cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(prev, f'{name}.png'), output_width=p.w)
print('ok', [p.pid for p in PAGES])

# flow catalog (every flow: source, destination, data, classification, protocol)
def nm(p, i): return p.nodes[i]['label'].split('\n')[0]
rows = ['# Data flow catalog (generated from the DFD model)', '',
        'Every flow on every DFD page, with its data, classification and protocol. Source of truth: `docs/architecture/dfd.drawio`. Images: `docs/architecture/dfd/*.svg`.', '']
for p in PAGES:
    rows += [f'## {p.pid}: {p.title.split(": ",1)[1]}', '', '| # | From | To | Data | Classification | Protocol | Direction |', '| --- | --- | --- | --- | --- | --- | --- |']
    k = 0
    for e in p.edges:
        if not e['data']: continue
        k += 1
        rows.append(f"| {p.pid}-F{k:02d} | {nm(p, e['s'])} | {nm(p, e['t'])} | {e['data']} | {e['cls'] or '-'} | {e['proto']} | {'both' if e['both'] else 'one way'}{' (planned)' if e['dashed'] else ''} |")
    rows.append('')
rows.append('Unlabeled arrows on L1-E (other sources to the log collector) carry the same flow as L1-E-F01: JSON security events (Internal) over stdout.')
open(os.path.join(out, 'flows.md'), 'w').write('\n'.join(rows) + '\n')
print('flows written')
