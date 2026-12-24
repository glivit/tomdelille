#!/usr/bin/env python3
"""Controleert de site: links, ankers, afbeeldingen, sitemap, hreflang en vergeten sjabloontekst.
Gebruik: python3 scripts/check.py"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / 'public'
SITE = 'https://tomdelille.be'
pages = {}
for f in list(ROOT.glob('*.html')) + list(ROOT.glob('fr/*.html')):
    url = '/' + f.relative_to(ROOT).as_posix()[:-5]
    pages[re.sub(r'index$', '', url)] = f.read_text()
errors = []
sitemap = set(re.findall(r'<loc>' + SITE + r'([^<]*)', (ROOT / 'sitemap.xml').read_text()))

for url, html in pages.items():
    for link in set(re.findall(r'(?:href|src)="([^"]+)"', html)):
        if re.match(r'(https?:|tel:|mailto:|data:)', link): continue
        path, _, anchor = link.partition('#')
        path = path or url
        if path.startswith(('assets/', '../assets/')): path = '/' + path.replace('../', '')
        if path.startswith('/assets/'):
            if not (ROOT / path[1:]).exists(): errors.append(f'{url}: bestand ontbreekt {path}')
        elif path not in pages: errors.append(f'{url}: dode link {link}')
        elif anchor and f'id="{anchor}"' not in pages[path]: errors.append(f'{url}: anker ontbreekt {link}')
    if url == '/404': continue
    if url not in sitemap: errors.append(f'{url}: staat niet in sitemap.xml')
    if f'rel="canonical" href="{SITE}{url}"' not in html: errors.append(f'{url}: canonical klopt niet')
    for lang, alt in re.findall(r'hreflang="(\w+)" href="' + SITE + r'([^"]*)"', html):
        if alt not in pages: errors.append(f'{url}: hreflang naar onbekende pagina {alt}')
        elif f'hreflang="nl" href="{SITE}' not in pages[alt]: errors.append(f'{alt}: hreflang ontbreekt')
    if re.search(r'TITEL|PAGINA-|KRUIMEL|OMSCHRIJVING|KORTE ZIN', html): errors.append(f'{url}: sjabloontekst niet vervangen')
errors += [f'sitemap: onbekende pagina {u}' for u in sitemap - set(pages)]
print('\n'.join(errors) or f'Alles in orde ({len(pages)} pagina\'s).')
sys.exit(bool(errors))
