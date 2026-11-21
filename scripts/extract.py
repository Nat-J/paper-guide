#!/usr/bin/env python3
"""Pull source material for a paper guide: page text, figure/table crops, project-page media.

  extract.py text    PAPER.pdf -o work/            # work/paper.txt with "=== page N ===" markers
  extract.py figures PAPER.pdf -o work/figs/       # auto-crop every "Fig. N" / "TABLE N" (--jpg for photos)
  extract.py page    PAPER.pdf 4 -o work/p4.png    # render one whole page (to pick a manual rect)
  extract.py crop    PAPER.pdf --page 4 --rect 50,60,560,300 -o work/figs/fig3.png   # PDF points; .jpg also works
  extract.py site    https://project.github.io/    # list videos / images / iframes / links

Needs PyMuPDF (pip install pymupdf).
"""
import argparse, html, os, re, sys, urllib.parse, urllib.request

CAPTION = re.compile(r'^(Fig\.|Figure|TABLE|Table)\s+([IVXLC]+|\d+)\s*[:.]')


def _fitz():
    try:
        import fitz
    except ImportError:
        sys.exit('PyMuPDF missing: pip install pymupdf')
    return fitz


def cmd_text(a):
    doc = _fitz().open(a.pdf)
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, 'paper.txt')
    with open(path, 'w', encoding='utf-8') as f:
        for i, page in enumerate(doc, 1):
            f.write(f'\n=== page {i} ===\n{page.get_text()}')
    print(f'{path}: {len(doc)} pages')


def _save(page, rect, path, dpi):
    fitz = _fitz()
    pix = page.get_pixmap(clip=rect & page.rect, dpi=dpi)
    pix.save(path, jpg_quality=85) if path.lower().endswith(('.jpg', '.jpeg')) else pix.save(path)


def _figure_rect(page, cap, is_table):
    """Guess the figure body: graphics stacked directly above the caption (below it for tables)."""
    fitz = _fitz()
    full = cap.width > page.rect.width * 0.55          # caption spans both columns
    x0, x1 = (page.rect.x0 + 30, page.rect.x1 - 30) if full else (cap.x0 - 6, cap.x1 + 6)
    boxes = [fitz.Rect(i['bbox']) for i in page.get_image_info()]
    boxes += [fitz.Rect(d['rect']) for d in page.get_drawings()]
    boxes = [b for b in boxes if b.x1 > x0 and b.x0 < x1 and b.height > 0.5 and page.rect.contains(b) and b.width < page.rect.width]
    if is_table:
        edge = cap.y1
        for b in sorted((b for b in boxes if b.y0 >= cap.y1 - 2), key=lambda b: b.y0):
            if b.y0 - edge > 45:
                break
            edge = max(edge, b.y1)
        return fitz.Rect(x0, cap.y1 + 1, x1, edge + 4) if edge > cap.y1 + 8 else None
    edge = cap.y0
    for b in sorted((b for b in boxes if b.y1 <= cap.y0 + 2), key=lambda b: -b.y1):
        if edge - b.y1 > 45:
            break
        edge = min(edge, b.y0)
    return fitz.Rect(x0, edge - 4, x1, cap.y0 - 1) if edge < cap.y0 - 8 else None


def cmd_figures(a):
    doc = _fitz().open(a.pdf)
    os.makedirs(a.out, exist_ok=True)
    seen = set()
    for n, page in enumerate(doc, 1):
        for b in page.get_text('blocks'):
            m = CAPTION.match(b[4].strip())
            if not m:
                continue
            is_table = m.group(1).lower().startswith('table')
            name = ('table' if is_table else 'fig') + m.group(2).lower()
            if name in seen:
                continue
            seen.add(name)
            cap = _fitz().Rect(b[:4])
            rect = _figure_rect(page, cap, is_table)
            caption = ' '.join(b[4].split())[:90]
            if rect is None:
                print(f'{name}: page {n} NO GRAPHICS FOUND, crop by hand | {caption}')
                continue
            path = os.path.join(a.out, name + ('.jpg' if a.jpg and not is_table else '.png'))
            _save(page, rect, path, a.dpi)
            print(f'{name}: page {n} rect {rect.x0:.0f},{rect.y0:.0f},{rect.x1:.0f},{rect.y1:.0f} -> {path} | {caption}')
    print('Auto-crops are guesses: open every image, re-crop wrong ones with "crop --page --rect". Text-only tables report NO GRAPHICS: transcribe them as HTML tables.')


def cmd_page(a):
    doc = _fitz().open(a.pdf)
    page = doc[a.number - 1]
    _save(page, page.rect, a.out, a.dpi)
    print(f'{a.out}: page {a.number}, {page.rect.width:.0f} x {page.rect.height:.0f} pt')


def cmd_crop(a):
    fitz = _fitz()
    page = fitz.open(a.pdf)[a.page - 1]
    _save(page, fitz.Rect(*map(float, a.rect.split(','))), a.out, a.dpi)
    print(a.out)


def cmd_site(a):
    req = urllib.request.Request(a.url, headers={'User-Agent': 'Mozilla/5.0'})
    page = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')
    page = re.sub(r'<!--.*?-->', '', page, flags=re.S)     # commented-out media is not on the page
    heading = ''
    token = re.compile(r'<h[1-4][^>]*>(.*?)</h[1-4]>|(?:src|href|poster|data-[\w-]+)\s*=\s*["\']([^"\']+)["\']', re.S | re.I)
    groups = {'video': [], 'image': [], 'embed': [], 'link': []}
    for m in token.finditer(page):
        if m.group(1) is not None:
            heading = html.unescape(re.sub(r'<[^>]+>|\s+', ' ', m.group(1))).strip()
            continue
        url = urllib.parse.urljoin(a.url, html.unescape(m.group(2)))
        low = url.lower().split('?')[0]
        if low.endswith(('.mp4', '.webm', '.mov', '.m4v')):
            kind = 'video'
        elif low.endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')) and m.group(0).lower().startswith(('src', 'data', 'poster')):
            kind = 'image'
        elif re.search(r'youtube\.com|youtu\.be|vimeo\.com|bilibili\.com', low):
            kind = 'embed'
        elif re.search(r'arxiv\.org|github\.com|huggingface\.co|openreview\.net|\.pdf$|\.html$', low):
            kind = 'link'
        else:
            continue
        if url not in [u for u, _ in groups[kind]]:
            groups[kind].append((url, heading))
    for kind, items in groups.items():
        print(f'\n## {kind} ({len(items)})')
        for url, near in items:
            print(f'{url}    [under: {near[:70]}]' if near else url)
    print('\nHeadings only locate each item. Read the page text around it for what it shows, and check any URL built by page scripts.')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('text'); s.add_argument('pdf'); s.add_argument('-o', '--out', default='work'); s.set_defaults(fn=cmd_text)
    s = sub.add_parser('figures'); s.add_argument('pdf'); s.add_argument('-o', '--out', default='work/figs'); s.add_argument('--dpi', type=int, default=170); s.add_argument('--jpg', action='store_true', help='save figures as JPEG q85 (tables stay PNG); re-crop line charts as .png with the printed rect'); s.set_defaults(fn=cmd_figures)
    s = sub.add_parser('page'); s.add_argument('pdf'); s.add_argument('number', type=int); s.add_argument('-o', '--out', required=True); s.add_argument('--dpi', type=int, default=110); s.set_defaults(fn=cmd_page)
    s = sub.add_parser('crop'); s.add_argument('pdf'); s.add_argument('--page', type=int, required=True); s.add_argument('--rect', required=True); s.add_argument('-o', '--out', required=True); s.add_argument('--dpi', type=int, default=170); s.set_defaults(fn=cmd_crop)
    s = sub.add_parser('site'); s.add_argument('url'); s.set_defaults(fn=cmd_site)
    a = p.parse_args()
    a.fn(a)


if __name__ == '__main__':
    main()
