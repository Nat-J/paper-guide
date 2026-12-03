#!/usr/bin/env python3
"""Turn a guide draft into one self-contained HTML file, then lint it.

  build.py work/guide.src.html -o paper_guide.html --paper work/paper.txt

Draft conventions (see assets/template.html):
  <!--GUIDE_CSS-->  <!--GUIDE_JS-->      replaced by assets/guide.css / assets/guide.js
  <img src="figs/fig2.jpg">              local images (relative to the draft) become data: URIs
  <video data-src="https://...">         remote media stays remote and loads only on click
"""
import argparse, base64, json, mimetypes, os, re, sys
from html.parser import HTMLParser

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def build(src):
    html = read(src)
    base = os.path.dirname(os.path.abspath(src))
    html = html.replace('<!--GUIDE_CSS-->', '<style>\n' + read(os.path.join(ASSETS, 'guide.css')) + '\n</style>')
    html = html.replace('<!--GUIDE_JS-->', '<script>\n' + read(os.path.join(ASSETS, 'guide.js')) + '\n</script>')

    def inline(m):
        path = m.group(2)
        if re.match(r'(data:|https?:|//)', path):
            return m.group(0)
        full = os.path.join(base, path)
        if not os.path.exists(full):
            sys.exit(f'missing image: {path}')
        mime = mimetypes.guess_type(full)[0] or 'image/png'
        with open(full, 'rb') as f:
            return f'{m.group(1)}data:{mime};base64,{base64.b64encode(f.read()).decode()}{m.group(3)}'

    html = re.sub(r'(<img\b[^>]*?\bsrc=")([^"]+)(")', inline, html)
    return re.sub(r'<section class="flow-player".*?</section>', lambda m: first_step(m.group(0)), html, flags=re.S)


def first_step(flow):
    """Write step 1 into the markup, so a viewer that blocks scripts shows one clean frame
    instead of every step at once. guide.js sets the same state when it runs."""
    in_svg = [False]

    def mark(m):
        tag = m.group(0)
        if tag.startswith('</svg'):
            in_svg[0] = False
        elif tag.startswith('<svg'):
            in_svg[0] = True
        elif 'data-show="' in tag and not steps(re.search(r'data-show="([^"]*)"', tag).group(1), 1):
            if not in_svg[0]:
                return tag if re.search(r'\shidden[\s>=]', tag) else tag[:-1] + ' hidden>'
            if 'class="' in tag:
                return tag if 'is-off' in tag else tag.replace('class="', 'class="is-off ', 1)
            return tag[:-2].rstrip() + ' class="is-off"/>' if tag.endswith('/>') else tag[:-1] + ' class="is-off">'
        return tag

    flow = re.sub(r'<svg\b[^>]*>|</svg>|<[a-zA-Z][^>]*>', mark, flow)
    if 'aria-current' not in flow:
        flow = flow.replace('data-go="1"', 'data-go="1" aria-current="step"', 1)
    total = re.search(r'data-steps="(\d+)"', flow)
    return flow.replace('<output></output>', f'<output>1 / {total.group(1)}</output>', 1) if total else flow


VOID = {'br', 'img', 'input', 'hr', 'meta', 'link', 'source', 'col', 'wbr', 'path', 'rect', 'circle', 'line',
        'polygon', 'polyline', 'ellipse', 'use', 'stop'}
PROSE = {'p', 'li', 'dd', 'td', 'th', 'blockquote', 'figcaption'}
# diagrams built from HTML boxes rather than SVG
DIAGRAMS = {'arch-board', 'state-flow', 'bar-chart', 'dot-chart', 'beginner-phases', 'tokens'}
INTERACTIVE = {'flow-player', 'goal-lab', 'concept-gallery'}


def steps(spec, k):
    """True if step k is in a data-show spec such as "1 3 5-7"."""
    for part in spec.split():
        a, _, b = part.partition('-')
        if a.isdigit() and int(a) <= k <= int(b if b.isdigit() else a):
            return True
    return False


class Density(HTMLParser):
    """Per chapter: visible prose characters versus pictures and interactions.

    Prose = text in paragraphs, list items and table cells that is on screen without a click
    (not inside <details>, hidden tab panels, or a drawing). Pictures = inline SVG drawings,
    <img>, <video>/<iframe>, <canvas>, and box diagrams (DIAGRAMS). Interactions = tab groups,
    slider labs, flow players, concept galleries, video switchers."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.chapters, self.cur = [], [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get('class') or '').split()
        if tag == 'section' and 'section' in cls and a.get('id'):
            self.cur = {'id': a['id'], 'prose': 0, 'pictures': 0, 'interactions': 0, 'run': 0, 'longest': 0, 'drawings': 0, 'shown': 0}
            self.chapters.append(self.cur)
        c = self.cur
        if c is not None:
            if tag == 'svg' and not any(f['tag'] == 'svg' for f in self.stack):
                c['_svg'] = 0
            visible = not any(f['hidden'] for f in self.stack)
            if tag == 'img' or tag in ('video', 'iframe', 'canvas'):
                c['pictures'] += 1
                c['shown'] += visible
                c['run'] = 0
            if DIAGRAMS & set(cls) and visible:
                c['pictures'] += 1
                c['shown'] += 1
                c['run'] = 0
            if INTERACTIVE & set(cls) or ('data-tabs' in a and not INTERACTIVE & set(cls)) or 'data-video-for' in a:
                c['interactions'] += 1
                c['shown'] += visible
                c['run'] = 0
        if tag in VOID:
            if c is not None and '_svg' in c:
                c['_svg'] += 1
            return
        # a flow-player element that is not part of step 1 is off screen at load
        later = 'data-show' in a and not steps(a['data-show'], 1)
        hidden = 'hidden' in a or later or tag in ('details', 'script', 'style', 'template', 'dialog')
        self.stack.append({'tag': tag, 'hidden': hidden})
        if c is not None and '_svg' in c:
            c['_svg'] += 1

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        while self.stack:
            f = self.stack.pop()
            if f['tag'] == tag:
                break
        c = self.cur
        if c is None:
            return
        if tag == 'svg' and '_svg' in c and not any(f['tag'] == 'svg' for f in self.stack):
            if c.pop('_svg') >= 8:             # a real drawing, not an icon
                c['pictures'] += 1
                c['drawings'] += 1
                c['shown'] += not any(f['hidden'] for f in self.stack)
                c['run'] = 0
        if tag == 'section' and not any(f['tag'] == 'section' for f in self.stack):
            self.cur = None

    def handle_data(self, data):
        c = self.cur
        if c is None or any(f['hidden'] or f['tag'] == 'svg' for f in self.stack):
            return
        if not any(f['tag'] in PROSE for f in self.stack):
            return
        n = len(re.sub(r'\s+', '', data))
        c['prose'] += n
        c['run'] += n
        c['longest'] = max(c['longest'], c['run'])


def density(html):
    d = Density()
    d.feed(re.sub(r'data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+', 'data:', html))
    return d.chapters


def squash(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def lint(html, paper=None):
    """Return (errors, warnings, counts). Errors are things a reader would hit as broken or untrue."""
    errors, warnings = [], []
    full = re.sub(r'data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+', 'data:', html)
    for token in re.findall(r'\{\{[^}]*\}\}|<!--GUIDE_\w+-->', full):
        errors.append(f'unfilled placeholder {token}')
    # markup only: code and comments mention attribute names without being markup
    text = re.sub(r'<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->', '', full, flags=re.S)

    ids = re.findall(r'\bid="([^"]+)"', text)
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        errors.append(f'duplicate id #{dup}')
    for target in sorted(set(re.findall(r'href="#([^"]+)"', text)) - set(ids)):
        errors.append(f'in-page link to missing #{target}')
    for tab in sorted(set(re.findall(r'data-tab="([^"]+)"', text)) - set(ids)):
        errors.append(f'data-tab points at missing #{tab}')

    def data(block_id):
        m = re.search(r'<script[^>]*id="%s"[^>]*>(.*?)</script>' % block_id, full, re.S)
        if not m:
            return {}
        try:
            return json.loads(m.group(1))
        except ValueError as e:
            errors.append(f'#{block_id} is not valid JSON: {e}')
            return {}

    glossary, edges = data('variable-glossary'), data('pipeline-edge-data')
    used = re.findall(r'data-variable-key="([^"]+)"', text)
    for key in sorted(set(used) - set(glossary)):
        errors.append(f'variable-term key "{key}" has no glossary entry')
    for key in sorted(set(glossary) - set(used)):
        warnings.append(f'glossary entry "{key}" is never used')
    for key, g in glossary.items():
        for field in ('symbol', 'name', 'definition'):
            if not g.get(field):
                errors.append(f'glossary "{key}" lacks {field}')
    nodes = set(re.findall(r'data-pipeline-node="([^"]+)"', text))
    for key in sorted(set(re.findall(r'data-pipeline-edge="([^"]+)"', text)) - set(edges)):
        errors.append(f'pipeline edge "{key}" has no entry in #pipeline-edge-data')
    for key, e in edges.items():
        for end in ('source', 'target'):
            if e.get(end) not in nodes:
                errors.append(f'pipeline edge "{key}" {end} "{e.get(end)}" is not a data-pipeline-node')

    for tag in re.findall(r'<(?:video|iframe|audio)\b[^>]*>', text):
        if re.search(r'\ssrc="', tag) or 'autoplay' in tag:
            errors.append(f'media must lazy-load (data-src, no autoplay): {tag[:80]}')
    for tag in re.findall(r'<img\b[^>]*>', text):
        if 'alt="' not in tag:
            errors.append(f'img without alt: {tag[:80]}')
        if re.search(r'src="https?:', tag):
            warnings.append(f'remote image (page will not work offline): {tag[:80]}')
    for tag in re.findall(r'<a\b[^>]*href="https?:[^>]*>', text):
        if 'target="_blank"' not in tag:
            warnings.append(f'external link without target="_blank": {tag[:80]}')

    chapters = re.findall(r'<section class="section[^"]*" id="([^"]+)"(.*?)</section>\s*(?=<section class="section|</main>)', text, re.S)
    if not chapters:
        errors.append('no <section class="section" id="..."> chapters found')
    for cid, chunk in chapters:
        if not re.search(r'arxiv\.org|class="source"|openreview\.net|doi\.org', chunk):
            warnings.append(f'chapter #{cid} cites no source (add a .source line with a page link)')
    for target in sorted(set(re.findall(r'data-video-for="([^"]+)"', text)) - set(ids)):
        errors.append(f'data-video-for points at missing #{target}')
    for no, block in re.findall(r'<span class="section-no">\s*(\d+)\s*</span>(.*?)(?=<span class="section-no">|</main>)', text, re.S):
        for pre in re.findall(r'<h3 class="block-title"[^>]*>\s*(\d+)\.\d+', block):
            if int(pre) != int(no):
                errors.append(f'chapter {no} contains a block-title numbered {pre}.x')
    rivals = len(re.findall(r'class="details rival"', text))
    if 'id="approach-contrast"' not in text or rivals < 2:
        errors.append(f'route contrast missing: need #approach-contrast with at least 2 <details class="details rival"> (found {rivals})')
    for part in ('rethink', 'rethink-blindspots', 'rethink-alternatives', 'rethink-transfer'):
        if f'id="{part}"' not in text:
            errors.append(f'rethink chapter incomplete: #{part} missing')
    chapters_d = density(html)
    prose = sum(c['prose'] for c in chapters_d)
    visual = sum(c['pictures'] + c['interactions'] for c in chapters_d)
    drawings = sum(c['drawings'] for c in chapters_d)
    if prose // max(visual, 1) > 380:
        errors.append(f'too much prose per visual: {prose} visible characters over {visual} pictures/interactions = {prose // max(visual, 1)} (limit 380). Draw more, or move detail into <details> and glossary cards')
    if drawings < 10:
        errors.append(f'only {drawings} redrawn SVG diagrams (need at least 10; the exemplar has 16)')
    for c in chapters_d:
        if c['id'] == 'reading':
            continue
        if c['shown'] == 0:
            errors.append(f'chapter #{c["id"]} shows no picture or interaction without a click')
        elif c['longest'] > 650:
            warnings.append(f'chapter #{c["id"]}: {c["longest"]} characters of prose in a row with no picture or interaction (aim for under 650)')
    for cls, label in (('flow-player', 'playable flow'), ('concept-gallery', 'concept gallery'), ('goal-lab', 'slider lab'), ('arch-board', 'structure board')):
        if f'class="{cls}' not in text:
            errors.append(f'no {label} (.{cls}) in the guide')
    shown = sum(c['shown'] for c in chapters_d)
    if shown * 2 < visual:
        errors.append(f'only {shown} of {visual} pictures/interactions are on screen without a click; keep at least half visible')
    for label in re.findall(r'<text\b[^>]*>((?:(?!</text>).)*)</text>', text, re.S):
        plain = re.sub(r'<[^>]+>', '', label).strip()
        if len(plain) > 30:
            warnings.append(f'{len(plain)}-character label inside a drawing; move it to the caption: "{plain[:30]}…"')
    for flow in re.findall(r'<section class="flow-player"(.*?)</section>', text, re.S):
        total = int((re.search(r'data-steps="(\d+)"', flow) or [0, 0])[1])
        cards = re.findall(r'class="flow-step"[^>]*data-show="([^"]+)"', flow) + re.findall(r'data-show="([^"]+)"[^>]*class="flow-step"', flow)
        for k in range(1, total + 1):
            n = sum(steps(spec, k) for spec in cards)
            if n != 1:
                errors.append(f'flow-player step {k} of {total} has {n} .flow-step cards (need exactly 1)')
        for go in re.findall(r'data-go="(\d+)"', flow):
            if not 1 <= int(go) <= total:
                errors.append(f'flow-player stage button data-go="{go}" is outside 1..{total}')
    quotes = [re.sub(r'<[^>]+>', '', q) for q in re.findall(r'<span class="original"[^>]*>(.*?)</span>', text, re.S)]
    if paper:
        source = squash(read(paper))
        for q in quotes:
            # an elided quote is checked piece by piece
            for piece in re.split(r'…|\.\.\.|\[[^\]]*\]', q):
                if len(squash(piece)) > 8 and squash(piece) not in source:
                    errors.append(f'quote is not verbatim from the paper: "{piece.strip()[:70]}"')
    elif quotes:
        warnings.append('quotes not checked against the paper (pass --paper work/paper.txt)')
    counts = {
        'chapters': len(chapters),
        'variable terms': len(used),
        'glossary entries': len(glossary),
        'paper-page citations': len(re.findall(r'href="[^"]+#page=\d+', text)),
        'paper figures': len(re.findall(r'data-zoom', text)),
        'videos': len(re.findall(r'class="video-shell', text)),
        'equations': len(re.findall(r'class="equation', text)),
        'interactive blocks': sum(c['interactions'] for c in chapters_d),
        'redrawn diagrams': drawings,
        'visible prose': prose,
        'prose per visual': prose // max(visual, 1),
        'original quotes': len(re.findall(r'class="paper-quote"', text)),
        'compared routes': rivals,
    }
    for name, floor in (('variable terms', 15), ('paper-page citations', 10), ('paper figures', 3), ('equations', 2), ('interactive blocks', 8), ('original quotes', 3)):
        if counts[name] < floor:
            warnings.append(f'only {counts[name]} {name} (exemplar standard: at least {floor})')
    return errors, warnings, counts


def report(chapters):
    print(f'{"chapter":16s}{"prose":>7s}{"pictures":>9s}{"drawn":>6s}{"interact":>9s}{"on load":>8s}{"prose/visual":>13s}{"longest run":>12s}')
    for c in chapters:
        visual = c['pictures'] + c['interactions']
        print(f'{c["id"]:16s}{c["prose"]:7d}{c["pictures"]:9d}{c["drawings"]:6d}{c["interactions"]:9d}{c["shown"]:8d}{c["prose"] // max(visual, 1):13d}{c["longest"]:12d}')
    prose = sum(c['prose'] for c in chapters)
    visual = sum(c['pictures'] + c['interactions'] for c in chapters)
    print(f'{"TOTAL":16s}{prose:7d}{sum(c["pictures"] for c in chapters):9d}{sum(c["drawings"] for c in chapters):6d}{sum(c["interactions"] for c in chapters):9d}{sum(c["shown"] for c in chapters):8d}{prose // max(visual, 1):13d}')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('src')
    p.add_argument('-o', '--out')
    p.add_argument('--paper', help='paper.txt from extract.py; every .paper-quote is checked against it')
    p.add_argument('--measure', action='store_true', help='only print the prose / picture table of an existing HTML file')
    a = p.parse_args()
    if a.measure:
        report(density(read(a.src)))
        return
    html = build(a.src)
    errors, warnings, counts = lint(html, a.paper)
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'{a.out}: {len(html) / 1e6:.2f} MB | ' + ', '.join(f'{v} {k}' for k, v in counts.items()))
    report(density(html))
    for w in warnings:
        print('warn:', w)
    for e in errors:
        print('ERROR:', e)
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
