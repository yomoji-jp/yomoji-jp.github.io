# JMdict（PyPI の jamdict-data に入っている jamdict.db）から、ゲームで入力できる
# ひらがな4文字のことばの一覧 words.txt を作る。
#  - 見出しの読み（カタカナはひらがなに直す）
#  - 動詞・形容詞・形容動詞・する動詞の、よく使う活用形
# 使い方: python3 tools/build_words.py jamdict.db words.txt
import sqlite3, sys
from collections import defaultdict

OK = set('ぁあぃいぅうぇえぉおかがきぎくぐけげこごさざしじすずせぜそぞただちぢっつづてでとどなにぬねのはばぱひびぴふぶぷへべぺほぼぽまみむめもゃやゅゆょよらりるれろゎわをんー')
SMALL = set('ぁぃぅぇぉっゃゅょゎ')

def hira(s):
    return ''.join(chr(ord(ch) - 0x60) if 'ァ' <= ch <= 'ヶ' else ch for ch in s)

# 五段動詞：語尾 → (あ段, い段, え段, お段, て, た)
GODAN = {
    'う': ('わ', 'い', 'え', 'お', 'って', 'った'), 'く': ('か', 'き', 'け', 'こ', 'いて', 'いた'),
    'ぐ': ('が', 'ぎ', 'げ', 'ご', 'いで', 'いだ'), 'す': ('さ', 'し', 'せ', 'そ', 'して', 'した'),
    'つ': ('た', 'ち', 'て', 'と', 'って', 'った'), 'ぬ': ('な', 'に', 'ね', 'の', 'んで', 'んだ'),
    'ぶ': ('ば', 'び', 'べ', 'ぼ', 'んで', 'んだ'), 'む': ('ま', 'み', 'め', 'も', 'んで', 'んだ'),
    'る': ('ら', 'り', 'れ', 'ろ', 'って', 'った'),
}
# 連用形につく形（たべます・たべたい など）
STEM = ['', 'ます', 'ました', 'ません', 'ましょう', 'たい', 'たく', 'たかった', 'そう', 'ながら']

def godan(w, iku=False):
    if not w or w[-1] not in GODAN: return []
    b = w[:-1]; a, i, e, o, te, ta = GODAN[w[-1]]
    if iku: te, ta = 'って', 'った'
    out = [b + i + s for s in STEM]
    out += [b + te, b + ta, b + ta + 'ら', b + ta + 'り', b + te + 'る', b + te + 'た', b + te + 'も']
    if w != 'ある':
        out += [b + a + s for s in ('ない', 'なかった', 'なく', 'ないで', 'ず', 'れる', 'れた', 'せる', 'せた')]
    out += [b + e + 'ば', b + e, b + e + 'る', b + e + 'た', b + e + 'ない', b + o + 'う']
    return out

def ichidan(w):
    if not w.endswith('る') or len(w) < 2: return []
    b = w[:-1]
    return [b + s for s in STEM] + [b + s for s in (
        'て', 'た', 'たら', 'たり', 'てる', 'てた', 'ても', 'ない', 'なかった', 'なく', 'ないで', 'ず', 'れば', 'よう', 'ろ',
        'られる', 'られた', 'させる', 'させた', 'れる')]

def adj_i(w):
    if not w.endswith('い') or len(w) < 2: return []
    b = w[:-2] + 'よ' if w.endswith('いい') else w[:-1]
    return [b + s for s in ('く', 'くて', 'くても', 'かった', 'ければ', 'さ', 'そう', 'くない', 'かろう', 'すぎ', 'げ', 'み')]

SURU = ['する', 'した', 'して', 'します', 'しない', 'させる', 'される', 'しよう', 'すれば', 'しろ', 'したい', 'しつつ']

def suru(w):
    return [w[:-2] + s for s in SURU] if w.endswith('する') else []

def kuru(w):
    if not w.endswith('くる'): return []
    b = w[:-2]
    return [b + s for s in ('き', 'きて', 'きた', 'きます', 'こない', 'こないで', 'きても', 'くれば', 'こよう', 'こい', 'きたい')]

def classes(p):
    if p.startswith('Godan verb - Iku'): return 'iku'
    if p.startswith('Godan verb'): return 'v5'
    if p in ('Ichidan verb', 'Ichidan verb - kureru special class'): return 'v1'
    if p.startswith('adjective (keiyoushi)'): return 'adj'
    if p.startswith('adjectival nouns'): return 'na'
    if p.startswith('noun or participle which takes the aux. verb suru'): return 'vs'
    if p.startswith('suru verb'): return 'vsi'
    if p.startswith('Kuru verb'): return 'vk'
    return None

def forms(w, cls):
    if cls == 'v5': return godan(w)
    if cls == 'iku': return godan(w, iku=True)
    if cls == 'v1': return ichidan(w)
    if cls == 'adj': return adj_i(w)
    if cls == 'na': return [w + s for s in ('な', 'だ', 'に', 'で', 'だった')]
    if cls == 'vs': return [w + s for s in SURU]
    if cls == 'vsi': return suru(w)
    if cls == 'vk': return kuru(w)
    return []

def good(w):
    return len(w) == 4 and set(w) <= OK and w[0] not in SMALL and w[0] not in 'んー'

def main(db, out):
    c = sqlite3.connect(db)
    pos = defaultdict(set)
    for idseq, p in c.execute('select s.idseq, p.text from pos p join Sense s on s.ID = p.sid'):
        k = classes(p)
        if k: pos[idseq].add(k)
    base, conj = set(), set()
    for idseq, t in c.execute('select idseq, text from Kana'):
        w = hira(t)
        if good(w): base.add(w)
        for k in pos.get(idseq, ()):
            conj.update(f for f in forms(w, k) if good(f))
    words = base | conj
    print(f'見出し {len(base)} 語 + 活用形で増えた分 {len(words - base)} 語 = {len(words)} 語')
    open(out, 'w', encoding='utf-8').write(''.join(sorted(words)))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
