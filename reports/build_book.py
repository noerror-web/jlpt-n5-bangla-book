from pathlib import Path
import html
import re

ROOT = Path(__file__).resolve().parent
source = (ROOT / 'jlpt-n5-bangla.txt').read_text(encoding='utf-8')

RUBY = re.compile(r'([^\s|《》<>()（）,、。「」]+)《([^《》]+)》')
KANA = set('ぁあぃいぅうぇえぉおかがきぎくぐけげこごさざしじすずせぜそぞただちぢっつづてでとどなにぬねのはばぱひびぴふぶぷへべぺほぼぽまみむめもゃやゅゆょよらりるれろわをん')
KANJI = re.compile(r'[\u4e00-\u9fff]')
DIGIT = re.compile(r'[0-9０-９]')
BOLD = re.compile(r'\*\*(.+?)\*\*')


def ruby(match):
    base, reading = match.group(1), match.group(2)
    start = 0
    while start < len(base) and not (KANJI.match(base[start]) or DIGIT.match(base[start])):
        start += 1
    end = len(base)
    while end > start and not (KANJI.match(base[end - 1]) or DIGIT.match(base[end - 1])):
        end -= 1
    head, core, tail = base[:start], base[start:end], base[end:]
    if head and reading.startswith(head):
        reading = reading[len(head):]
    if tail and reading.endswith(tail):
        reading = reading[:-len(tail)]
    if not core or not reading:
        return base
    return f'{head}<ruby>{core}<rt>{reading}</rt></ruby>{tail}'


def inline(text):
    text = html.escape(text)
    text = RUBY.sub(ruby, text)
    return BOLD.sub(r'<strong>\1</strong>', text)


def plain(text):
    return re.sub(r'《[^》]+》', '', text)


pages, titles, entries = [], [], []

for number, chunk in enumerate(source.strip().split('\n===\n'), 1):
    lines = chunk.strip().splitlines()
    kind = 'normal'
    if lines[0].startswith('@'):
        kind = lines.pop(0)[1:].strip()
    flags = kind.split('+')
    want_toc = 'toc' in flags
    kind = ' '.join(f for f in flags if f != 'toc') or 'normal'
    title = lines.pop(0).removeprefix('# ').strip()
    titles.append(title)
    if want_toc:
        entries.append((number, title))

    content = [f'<h1>{inline(title)}</h1>']
    table, bullets = [], []
    band_open = False

    def flush():
        if table:
            head = [c.strip() for c in table[0]]
            cls = ' class="num"' if head and head[0] in ('#', 'ক্রম', 'নং') else ''
            content.append(f'<table{cls}>')
            for index, cells in enumerate(table):
                tag = 'th' if index == 0 else 'td'
                content.append('<tr>' + ''.join(
                    f'<{tag}>{inline(c)}</{tag}>' for c in cells) + '</tr>')
            content.append('</table>')
            table.clear()
        if bullets:
            content.append('<ul>' + ''.join(f'<li>{inline(b)}</li>' for b in bullets) + '</ul>')
            bullets.clear()

    for line in lines:
        stripped = line.strip()
        if stripped.startswith('|'):
            if bullets:
                flush()
            table.append([x.strip() for x in stripped.strip('|').split('|')])
            continue
        if stripped.startswith('- '):
            if table:
                flush()
            bullets.append(stripped[2:])
            continue
        flush()
        if stripped.startswith('### '):
            content.append(f'<h3>{inline(stripped[4:])}</h3>')
        elif stripped.startswith('## '):
            content.append(f'<h2>{inline(stripped[3:])}</h2>')
        elif stripped.startswith('!! '):
            content.append(f'<div class="warn">{inline(stripped[3:])}</div>')
        elif stripped.startswith('> '):
            content.append(f'<blockquote>{inline(stripped[2:])}</blockquote>')
        elif stripped == '@contents':
            content.append('CONTENTS_SLOT')
        elif stripped.startswith('! '):
            name, _, arg = stripped[2:].partition(' ')
            if name == 'band':
                content.append('<div class="band">' if not band_open else '</div><div class="band">')
                band_open = True
            elif name in ('line', 'spacer'):
                if band_open:
                    content.append('</div>')
                    band_open = False
                content.append(f'<div class="{name}"></div>')
            elif name == 'big':
                content.append(f'<div class="big">{inline(arg)}</div>')
            else:
                content.append(f'<div class="{name}">{inline(arg)}</div>')
        elif stripped:
            content.append(f'<p>{inline(stripped)}</p>')
    flush()
    if band_open:
        content.append('</div>')

    eyebrow = '' if kind in ('cover', 'back') else (
        '<div class="eyebrow">JLPT N5 · দুই দিনের রিভিশন · Md Mominur Islam</div>')
    footer = '' if kind in ('cover', 'back') else (
        f'<footer><span>N5 · বাংলা রিভিশন</span><span>{number}</span></footer>')
    pages.append(
        f'<section class="page {kind}" id="p{number}"><div class="page-content">{eyebrow}'
        f'{"".join(content)}</div>{footer}</section>')

rows = [f'<tr><td><a href="#p{num}">{inline(title)}</a></td><td>{num}</td></tr>'
        for num, title in entries]
slots = sum(page.count('CONTENTS_SLOT') for page in pages)
slots = max(slots, 1)
size = -(-len(rows) // slots)
chunks = [rows[i:i + size] for i in range(0, len(rows), size)]
chunks += [[]] * (slots - len(chunks))
chunks = [f'<table class="toc">{"".join(chunk)}</table>' for chunk in chunks]

css = (ROOT / 'book.css').read_text(encoding='utf-8')
document = ('<!doctype html><html lang="bn"><head><meta charset="utf-8">'
            '<title>JLPT N5 — দুই দিনের বাংলা রিভিশন | Md Mominur Islam</title>'
            '<style>' + css + '</style></head><body>' + ''.join(pages) + '</body></html>')

for chunk in chunks:
    document = document.replace('CONTENTS_SLOT', chunk, 1)

out = ROOT / 'jlpt-n5-bangla.html'
out.write_text(document, encoding='utf-8')
print(f'Built {len(pages)} pages, {len(entries)} contents entries, '
      f'{document.count("<ruby>")} furigana groups -> {out.name}')
