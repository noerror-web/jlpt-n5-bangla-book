"""Add furigana to bare kanji in the manuscript.

Existing 漢字《かんじ》 spans are left alone. A curated list wins over the
tokenizer for words it reads badly (counting words, irregular dates).
"""
import re
import sys
from pathlib import Path

from janome.tokenizer import Tokenizer

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'jlpt-n5-bangla.txt'

KANJI = re.compile(r'[\u4e00-\u9fff]')
RUBY_SPAN = re.compile(r'([^\s|《》<>()（）,、。「」]+《[^《》]+》)')
# Sections whose answers must not be printed as furigana.
NO_FURIGANA = re.compile(r'^# (?:কাঞ্জি [১-৫]|নমুনা প্রশ্ন: 文字[^#]*\(১–১০\))')

OVERRIDES = {
    '今日': 'きょう', '明日': 'あした', '昨日': 'きのう', '今日中': 'きょうじゅう',
    '一昨日': 'おととい', '明後日': 'あさって', '今朝': 'けさ', '今晩': 'こんばん',
    '一人': 'ひとり', '二人': 'ふたり', '一日': 'いちにち', '二十歳': 'はたち',
    '上手': 'じょうず', '下手': 'へた', '毎朝': 'まいあさ', '毎晩': 'まいばん',
    '今週': 'こんしゅう', '来週': 'らいしゅう', '先週': 'せんしゅう', '毎週': 'まいしゅう',
    '今月': 'こんげつ', '来月': 'らいげつ', '先月': 'せんげつ', '毎月': 'まいつき',
    '今年': 'ことし', '去年': 'きょねん', '来年': 'らいねん', '毎年': 'まいとし',
    '午前': 'ごぜん', '午後': 'ごご', '時計': 'とけい', '大人': 'おとな',
    '一日中': 'いちにちじゅう', '両親': 'りょうしん', '兄弟': 'きょうだい',
    '何時': 'なんじ', '何曜日': 'なんようび',
    '何月': 'なんがつ', '何日': 'なんにち', '何分': 'なんぷん', '何人': 'なんにん',
    '何歳': 'なんさい', '何個': 'なんこ', '何本': 'なんぼん', '何枚': 'なんまい',
    '七時': 'しちじ', '四時': 'よじ', '九時': 'くじ', '三時': 'さんじ', '一時': 'いちじ',
    '二時': 'にじ', '五時': 'ごじ', '六時': 'ろくじ', '八時': 'はちじ', '十時': 'じゅうじ',
    '十一時': 'じゅういちじ', '十二時': 'じゅうにじ', '三時半': 'さんじはん', '六時半': 'ろくじはん',
    '十二時半': 'じゅうにじはん', '一階': 'いっかい', '三階': 'さんがい', '五階': 'ごかい',
    '三回': 'さんかい', '二回': 'にかい', '一週間': 'いっしゅうかん', '三時間': 'さんじかん',
    '日本': 'にほん', '日本語': 'にほんご', '日本人': 'にほんじん', '辞書形': 'じしょけい',
    'ます形': 'ますけい', 'て形': 'てけい', 'ない形': 'ないけい', '三人': 'さんにん',
    '四人': 'よにん', '雨の日': 'あめのひ', '一人で': 'ひとりで',
    '万': 'まん', '３月': 'さんがつ', '４月': 'しがつ', '７月': 'しちがつ',
    '９月': 'くがつ', '４時': 'よじ', '５時': 'ごじ', '７時': 'しちじ', '９時': 'くじ',
    '３時半': 'さんじはん', '２０歳': 'はたち', '１２日': 'じゅうににち', '１月': 'いちがつ',
    '８月': 'はちがつ', '１０月': 'じゅうがつ', '１１月': 'じゅういちがつ', '１２月': 'じゅうにがつ',
    '２月': 'にがつ', '６月': 'ろくがつ', '５月': 'ごがつ', '後で': 'あとで', '出ます': 'でます', '着ます': 'きます',
    '時々': 'ときどき', '出して': 'だして', '出さない': 'ださない', '着て': 'きて',
    '聴解': 'ちょうかい', '聴解試験': 'ちょうかいしけん', '読解': 'どっかい',
    '普通形': 'ふつうけい',
    '聞': 'きく', '読': 'よむ', '働': 'はたらく', '閉': 'しめる', '習': 'ならう',
}

tokenizer = Tokenizer()


def to_hiragana(text):
    out = []
    for ch in text:
        code = ord(ch)
        if 0x30A1 <= code <= 0x30F6:
            out.append(chr(code - 0x60))
        else:
            out.append(ch)
    return ''.join(out)


def annotate_token(surface):
    if not KANJI.search(surface) or '《' in surface:
        return surface
    reading = ''.join(t.reading for t in tokenizer.tokenize(surface))
    if not reading or reading == '*':
        return surface
    reading = to_hiragana(reading)
    if not reading:
        return surface

    return f'{surface}《{reading}》'


def apply_overrides(text):
    if '《' in text:
        return text
    keys = sorted(OVERRIDES, key=len, reverse=True)
    pattern = re.compile('|'.join(re.escape(k) for k in keys))
    return pattern.sub(lambda m: f'{m.group(0)}《{OVERRIDES[m.group(0)]}》', text)


def annotate(line):
    parts = RUBY_SPAN.split(line)
    out = []
    for part in parts:
        if '《' in part or not KANJI.search(part):
            out.append(part)
            continue
        part = apply_overrides(part)
        chunks = re.split(r'([^\s|《》<>()（）,、。「」]+《[^《》]+》)', part)
        rebuilt = []
        for chunk in chunks:
            if '《' in chunk or not chunk.strip():
                rebuilt.append(chunk)
                continue
            lead_ws = chunk[:len(chunk) - len(chunk.lstrip())]
            trail_ws = chunk[len(chunk.rstrip()):]
            core = chunk.strip()
            body = ''.join(annotate_token(t.surface) for t in tokenizer.tokenize(core))
            rebuilt.append(lead_ws + body + trail_ws)
        out.append(''.join(rebuilt))
    return ''.join(out)


PAIR = re.compile(r'^([^\s]+)\s+([ぁ-ゖー]+)$')
REV = re.compile(r'^([ぁ-ゖー、]+)\s+([^\s]+)$')
PAREN = re.compile(r'([\u4e00-\u9fff]+)（([ぁ-ゖー]+)）')


def cell(text):
    t = text.strip()
    if not t or not KANJI.search(t):
        return t
    if '《' in t:
        return annotate(t)
    m = PAIR.match(t)
    if m and KANJI.search(m.group(1)):
        return f'{m.group(1)}《{m.group(2)}》'
    t = PAREN.sub(lambda m: f'{m.group(1)}《{m.group(2)}》', t)
    return annotate(t)


def table(line):
    cells = line.strip().strip('|').split('|')
    return '|' + '|'.join(f' {cell(c)} ' for c in cells) + '|'


BASE = re.compile(r'([^\s|《》<>()（）,、「」。]+)《([^《》]+)》')
KANA_SET = set('ぁあぃいぅうぇえぉおかがきぎくぐけげこごさざしじすずせぜそぞただちぢっつづてでとどなにぬねのはばぱひびぴふぶぷへべぺほぼぽまみむめもゃやゅゆょよらりるれろわをん')


def tidy(match):
    base, reading = match.group(1), match.group(2)
    lead = 0
    while lead < len(base) - 1:
        ch = base[lead]
        if ch in KANA_SET:
            if reading.startswith(base[:lead + 1]):
                break
            lead += 1
            continue
        break
    return base[:lead] + f'{base[lead:]}《{reading}》'


def dedupe(text):
    text = re.sub(r'《([^《》]+)》\s*[（(]\1[）)]', r'《\1》', text)
    text = re.sub(r'《([^《》]+)》《\1》', r'《\1》', text)

    def merge(m):
        ruby, kana = m.group(1), m.group(2)
        readings = ''.join(re.findall(r'《([^《》]+)》', ruby))
        return ruby if readings == kana else m.group(0)

    return re.sub(r'((?:[^\s《》]*《[^》]+》)+)\s+([ぁ-ゖー]+)', merge, text)


def main():
    text = SRC.read_text(encoding='utf-8')
    lines = text.splitlines()
    changed = 0
    skip = False
    for i, line in enumerate(lines):
        if line.startswith('# '):
            skip = bool(NO_FURIGANA.match(line))
        stripped = line.strip()
        if skip:
            continue
        if stripped.startswith('|'):
            new = table(line)
        else:
            new = annotate(line)
        if new != line:
            changed += 1
            lines[i] = new
    text = '\n'.join(lines) + '\n'
    text = BASE.sub(tidy, text)
    text = dedupe(text)
    SRC.write_text(text, encoding='utf-8')
    print(f'annotated lines: {changed} / {len(lines)}')


if __name__ == '__main__':
    sys.exit(main())
