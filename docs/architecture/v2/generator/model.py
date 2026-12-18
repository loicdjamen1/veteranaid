"""VeteranAid DFD model -> draw.io pages + SVG (one source for both)."""
import html, math

# Presentation standard: one restrained palette. Light grey processes, white
# stores and external entities, dark slate outlines; red dashed outlines only
# for trust boundaries. Organizations are told apart by labels, not colors.
SLATE = '#334155'
COL = {
    'ext': ('#ffffff', SLATE), 'shared': ('#f1f3f5', SLATE),
    'md': ('#f1f3f5', SLATE), 'va': ('#f1f3f5', SLATE),
    'planned': ('#ffffff', '#94a3b8'), 'ai': ('#f1f3f5', SLATE),
}
RED = '#b42318'

def node_colors(n):
    if n['zone'] == 'planned': return COL['planned']
    if n['kind'] in ('ext', 'store'): return ('#ffffff', SLATE)
    return ('#f1f3f5', SLATE)
VERSION = 'Architecture v2 · 2026-12-17'

class Page:
    def __init__(self, pid, title, w, h, status='Production design (every profile uses it)'):
        self.pid, self.title, self.w, self.h, self.status = pid, title, w, h, status
        self.nodes, self.bounds, self.edges, self.lines, self.notes = {}, [], [], [], []
    def n(self, nid, label, kind, x, y, w, h, zone='shared'):
        self.nodes[nid] = dict(id=nid, label=label, kind=kind, x=x, y=y, w=w, h=h, zone=zone)
    def b(self, label, x, y, w, h, kind='tb'):
        self.bounds.append(dict(label=label, x=x, y=y, w=w, h=h, kind=kind))
    def e(self, s, t, data, cls, proto, pts=None, both=False, dashed=False, lp=None):
        self.edges.append(dict(s=s, t=t, data=data, cls=cls, proto=proto, pts=pts or [], both=both, dashed=dashed, lp=lp))
    def wall(self, x1, y1, x2, y2, label):
        self.lines.append((x1, y1, x2, y2, label))
    def note(self, x, y, text):
        self.notes.append((x, y, text))

def center(n):
    return (n['x'] + n['w'] / 2, n['y'] + n['h'] / 2)

def clip(n, toward):
    cx, cy = center(n); dx, dy = toward[0] - cx, toward[1] - cy
    if dx == 0 and dy == 0: return (cx, cy)
    sx = (n['w'] / 2) / abs(dx) if dx else 1e9
    sy = (n['h'] / 2) / abs(dy) if dy else 1e9
    s = min(sx, sy)
    return (cx + dx * s, cy + dy * s)

def path(p, e):
    s, t = p.nodes[e['s']], p.nodes[e['t']]
    pts = e['pts']
    a = clip(s, pts[0] if pts else center(t))
    z = clip(t, pts[-1] if pts else center(s))
    return [a] + pts + [z]

def label_pos(pl, e):
    if e['lp']: return e['lp']
    # middle of longest segment
    best, bl = None, -1
    for (x1, y1), (x2, y2) in zip(pl, pl[1:]):
        L = math.hypot(x2 - x1, y2 - y1)
        if L > bl: bl, best = L, ((x1 + x2) / 2, (y1 + y2) / 2)
    return best

def elabel(e):
    if not e["data"] and not e["proto"]: return ""
    return f"{e['data']} ({e['cls']})\n{e['proto']}" if e['cls'] else f"{e['data']}\n{e['proto']}"

def _ov(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])

def place_labels(p):
    obst = [(n['x'] - 3, n['y'] - 3, n['x'] + n['w'] + 3, n['y'] + n['h'] + 3) for n in p.nodes.values()]
    for b in p.bounds:  # boundary caption strip
        bl = b['label'].split('\n')
        obst.append((b['x'], b['y'], b['x'] + 14 + max(len(l) for l in bl) * 6.2, b['y'] + 6 + 15 * len(bl)))
    for (x1, y1, x2, y2, lab) in p.lines:
        obst.append((x1 - 6, y1 - 20, x1 + 12 + len(lab) * 6.4, y1))
    for (nx, ny, t) in p.notes:
        tl = t.split('\n'); obst.append((nx, ny - 12, nx + max(len(l) for l in tl) * 6, ny - 6 + 14 * len(tl)))
    obst.append((0, 0, 560, 54)); obst.append((0, p.h - 44, p.w, p.h))
    out, used = [], []
    for e in p.edges:
        t = elabel(e)
        if not t: continue
        lines = t.split('\n'); wd = max(len(l) for l in lines) * 5.6 + 8; ht = len(lines) * 13 + 4
        pl = path(p, e)
        cands = []
        if e['lp']:
            out.append((e['lp'][0], e['lp'][1], t)); lines_=t.split('\n')
            used.append((e['lp'][0] - wd / 2 - 2, e['lp'][1] - ht / 2 - 2, e['lp'][0] + wd / 2 + 2, e['lp'][1] + ht / 2 + 2)); continue
        segs = sorted(zip(pl, pl[1:]), key=lambda s: -math.hypot(s[1][0] - s[0][0], s[1][1] - s[0][1]))
        for (x1, y1), (x2, y2) in segs:
            L = math.hypot(x2 - x1, y2 - y1) or 1
            nx_, ny_ = -(y2 - y1) / L, (x2 - x1) / L
            vert = abs(x2 - x1) < abs(y2 - y1)
            for tt in (0.5, 0.35, 0.65, 0.22, 0.78, 0.12, 0.88):
                cx, cy = x1 + (x2 - x1) * tt, y1 + (y2 - y1) * tt
                offs = [(0, 0)]
                for k in (ht / 2 + 4, ht + 8):
                    offs += [(nx_ * k, ny_ * k), (-nx_ * k, -ny_ * k)]
                if vert:
                    offs += [(wd / 2 + 6, 0), (-(wd / 2 + 6), 0)]
                for dx, dy in offs:
                    cands.append((cx + dx, cy + dy, math.hypot(dx, dy)))
        best, bscore = None, 1e18
        for (cx, cy, dist) in cands:
            r = (cx - wd / 2, cy - ht / 2, cx + wd / 2, cy + ht / 2)
            if r[0] < 2 or r[2] > p.w - 2: continue
            sc = sum(1 for o in obst if _ov(r, o)) * 1000 + sum(1 for u in used if _ov(r, u)) * 1500 + dist
            if sc < bscore: best, bscore = (cx, cy), sc
        used.append((best[0] - wd / 2 - 2, best[1] - ht / 2 - 2, best[0] + wd / 2 + 2, best[1] + ht / 2 + 2))
        out.append((best[0], best[1], t))
    return out

# ---------- SVG ----------
def esc(s): return html.escape(s, quote=True)

def svg_text(x, y, text, size=12, anchor='middle', bold_first=False, color='#222', lh=None):
    lines = text.split('\n'); lh = lh or size * 1.25
    y0 = y - (len(lines) - 1) * lh / 2 + size * 0.35
    out = []
    for i, l in enumerate(lines):
        w = 'bold' if (bold_first and i == 0) else 'normal'
        out.append(f'<text x="{x:.1f}" y="{y0 + i * lh:.1f}" font-family="Helvetica, Arial, sans-serif" font-size="{size}" font-weight="{w}" text-anchor="{anchor}" fill="{color}">{esc(l)}</text>')
    return '\n'.join(out)

def to_svg(p):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{p.w}" height="{p.h}" viewBox="0 0 {p.w} {p.h}">',
         '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker></defs>',
         f'<rect width="{p.w}" height="{p.h}" fill="#ffffff"/>']
    o.append(svg_text(20, 24, p.title, 18, 'start', True))
    o.append(svg_text(20, 46, f"VeteranAid (fictional) · {p.status} · {VERSION}", 11, 'start', color='#666'))
    for b in p.bounds:
        fill = {'tb': 'none', 'md': 'none', 'va': 'none', 'box': 'none'}[b['kind']]
        stroke = '#94a3b8' if b['kind'] == 'box' else RED
        o.append(f'<rect x="{b["x"]}" y="{b["y"]}" width="{b["w"]}" height="{b["h"]}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.6" stroke-dasharray="8 5"/>')
        nl = b['label'].count('\n'); o.append(svg_text(b['x'] + 10, b['y'] + 18 + nl * 7.2, b['label'], 11.5, 'start', color=stroke if b['kind'] != 'box' else '#555'))
    for (x1, y1, x2, y2, lab) in p.lines:
        o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{RED}" stroke-width="5"/>')
        o.append(svg_text(x1 + 8, y1 - 10, lab, 11, 'start', True, RED))
    for e in p.edges:
        pl = path(p, e)
        d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pl)
        ms = 'marker-start="url(#ar)" ' if e['both'] else ''
        da = 'stroke-dasharray="6 4" ' if e['dashed'] else ''
        o.append(f'<path d="{d}" fill="none" stroke="#333" stroke-width="1.3" {da}{ms}marker-end="url(#ar)"/>')
    for nid, n in p.nodes.items():
        fill, stroke = node_colors(n)
        da = ' stroke-dasharray="6 4"' if n['zone'] == 'planned' else ''
        x, y, w, h = n['x'], n['y'], n['w'], n['h']
        if n['kind'] == 'store':
            o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="none"/>')
            o.append(f'<path d="M{x + w},{y} L{x},{y} L{x},{y + h} L{x + w},{y + h}" fill="none" stroke="{stroke}" stroke-width="1.6"{da}/>')
            o.append(f'<line x1="{x + 44}" y1="{y}" x2="{x + 44}" y2="{y + h}" stroke="{stroke}" stroke-width="1"/>')
            lab = n['label'].split('\n'); sid = lab[0].split(' ')[0]
            o.append(svg_text(x + 22, y + h / 2, sid, 11.5, 'middle', True))
            rest = '\n'.join([lab[0][len(sid) + 1:]] + lab[1:])
            o.append(svg_text(x + 50, y + h / 2, rest, 11.5, 'start', True))
        else:
            rx = 14 if n['kind'] == 'proc' else 2
            o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"{da}/>')
            o.append(svg_text(x + w / 2, y + h / 2, n['label'], 11.5, 'middle', True))
    placed = []
    for (lx, ly, t) in place_labels(p):
        lines = t.split('\n')
        wd = max(len(l) for l in lines) * 5.6 + 8; ht = len(lines) * 13 + 4
        o.append(f'<rect x="{lx - wd / 2:.1f}" y="{ly - ht / 2:.1f}" width="{wd:.1f}" height="{ht}" fill="#ffffff" fill-opacity="0.94" stroke="none"/>')
        o.append(svg_text(lx, ly, t, 10, 'middle', color='#333', lh=13))
    for (x, y, t) in p.notes:
        o.append(svg_text(x, y, t, 11, 'start', color='#444', lh=14))
    # legend
    lx, ly = 20, p.h - 30
    o.append(f'<rect x="{lx}" y="{ly}" width="22" height="14" rx="1" fill="#ffffff" stroke="{SLATE}"/>')
    o.append(svg_text(lx + 28, ly + 7, 'External entity', 10.5, 'start'))
    o.append(f'<rect x="{lx + 130}" y="{ly}" width="22" height="14" rx="5" fill="#f1f3f5" stroke="{SLATE}"/>')
    o.append(svg_text(lx + 158, ly + 7, 'Process', 10.5, 'start'))
    o.append(f'<path d="M{lx + 262},{ly} L{lx + 240},{ly} L{lx + 240},{ly + 14} L{lx + 262},{ly + 14}" fill="none" stroke="{SLATE}"/>')
    o.append(svg_text(lx + 268, ly + 7, 'Data store', 10.5, 'start'))
    o.append(f'<rect x="{lx + 350}" y="{ly}" width="22" height="14" rx="1" fill="#ffffff" stroke="#94a3b8" stroke-dasharray="4 3"/>')
    o.append(svg_text(lx + 378, ly + 7, 'Planned or open', 10.5, 'start'))
    o.append(f'<line x1="{lx + 480}" y1="{ly + 7}" x2="{lx + 520}" y2="{ly + 7}" stroke="{RED}" stroke-width="1.6" stroke-dasharray="8 5"/>')
    o.append(svg_text(lx + 526, ly + 7, 'Trust boundary', 10.5, 'start'))
    o.append(svg_text(lx + 630, ly + 7, 'Flow label: data (classification), then protocol', 10.5, 'start'))
    o.append('</svg>')
    return '\n'.join(o)

# ---------- draw.io ----------
def x(s): return html.escape(s, quote=True)

def to_drawio_diagram(p):
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
    k = 0
    def cid():
        nonlocal k; k += 1; return f'{p.pid}-{k}'
    cells.append(f'<mxCell id="{cid()}" value="{x("<b>" + p.title + "</b><br>VeteranAid (fictional) · " + p.status + " · " + VERSION)}" style="text;html=1;align=left;verticalAlign=top;fontSize=14;" vertex="1" parent="1"><mxGeometry x="20" y="6" width="900" height="44" as="geometry"/></mxCell>')
    for b in p.bounds:
        fill = {'tb': 'none', 'md': 'none', 'va': 'none', 'box': 'none'}[b['kind']]
        stroke = '#94a3b8' if b['kind'] == 'box' else RED
        st = f'rounded=1;arcSize=2;dashed=1;dashPattern=8 5;fillColor={fill};strokeColor={stroke};strokeWidth=1.6;verticalAlign=top;align=left;spacingLeft=8;fontColor={stroke};html=1;whiteSpace=wrap;'
        cells.append(f'<mxCell id="{cid()}" value="{x(b["label"])}" style="{st}" vertex="1" parent="1"><mxGeometry x="{b["x"]}" y="{b["y"]}" width="{b["w"]}" height="{b["h"]}" as="geometry"/></mxCell>')
    for (x1, y1, x2, y2, lab) in p.lines:
        cells.append(f'<mxCell id="{cid()}" value="{x(lab)}" style="endArrow=none;html=1;strokeColor={RED};strokeWidth=5;fontColor={RED};fontStyle=1;align=left;" edge="1" parent="1"><mxGeometry relative="1" as="geometry"><mxPoint x="{x1}" y="{y1}" as="sourcePoint"/><mxPoint x="{x2}" y="{y2}" as="targetPoint"/></mxGeometry></mxCell>')
    ids = {}
    for nid, n in p.nodes.items():
        fill, stroke = node_colors(n)
        dash = 'dashed=1;' if n['zone'] == 'planned' else ''
        lab = n['label'].split('\n')
        val = '<b>' + x(lab[0]) + '</b>' + ''.join('<br>' + x(l) for l in lab[1:])
        if n['kind'] == 'store':
            st = f'shape=partialRectangle;right=0;html=1;whiteSpace=wrap;fillColor={fill};strokeColor={stroke};strokeWidth=1.6;align=left;spacingLeft=10;{dash}'
        else:
            st = f'rounded={1 if n["kind"] == "proc" else 0};html=1;whiteSpace=wrap;fillColor={fill};strokeColor={stroke};strokeWidth=1.6;{dash}'
        i = cid(); ids[nid] = i
        cells.append(f'<mxCell id="{i}" value="{x(val)}" style="{st}" vertex="1" parent="1"><mxGeometry x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" as="geometry"/></mxCell>')
    for e in p.edges:
        st = 'html=1;rounded=0;endArrow=block;endFill=1;fontSize=10;labelBackgroundColor=#ffffff;' + ('startArrow=block;startFill=1;' if e['both'] else '') + ('dashed=1;' if e['dashed'] else '')
        pts = ''.join(f'<mxPoint x="{a}" y="{b}"/>' for a, b in e['pts'])
        arr = f'<Array as="points">{pts}</Array>' if pts else ''
        val = x(elabel(e)).replace('\n', '&lt;br&gt;')
        cells.append(f'<mxCell id="{cid()}" value="{val}" style="{st}" edge="1" parent="1" source="{ids[e["s"]]}" target="{ids[e["t"]]}"><mxGeometry relative="1" as="geometry">{arr}</mxGeometry></mxCell>')
    for (nx, ny, t) in p.notes:
        cells.append(f'<mxCell id="{cid()}" value="{x(t).replace(chr(10), "&lt;br&gt;")}" style="text;html=1;align=left;verticalAlign=top;fontSize=11;whiteSpace=wrap;" vertex="1" parent="1"><mxGeometry x="{nx}" y="{ny - 12}" width="420" height="60" as="geometry"/></mxCell>')
    model = f'<mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" page="1" pageWidth="{p.w}" pageHeight="{p.h}"><root>{"".join(cells)}</root></mxGraphModel>'
    return f'<diagram id="{p.pid}" name="{x(p.pid + " " + p.title)}">{model}</diagram>'

def to_drawio(pages):
    return '<mxfile host="app.diagrams.net" version="24.0.0">' + ''.join(to_drawio_diagram(p) for p in pages) + '</mxfile>'
