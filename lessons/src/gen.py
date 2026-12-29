"""차시 원고(src/g12.py 등)를 명세 JSON(specs/)으로 바꾼다.

원고는 차시마다 활동 4개와 표지 문구만 적는다. 나머지(차시 정보·성취수준·진단 문항·학습 목표·
안내 카드·마무리)는 커리큘럼(src/curriculum.json, 커리큘럼 엑셀에서 뽑음)에서 채운다.
사용법: python3 src/gen.py g12 [차시 번호 …]   → specs/초1~2-듣기-02.json …
"""
import json, os, re, sys, random, importlib
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(D)
CUR = json.load(open(f'{D}/curriculum.json', encoding='utf-8'))
G = {'g12': '초1~2', 'g34': '초3~4', 'g56': '초5~6'}
GN = {'초1~2': '1,2', '초3~4': '3,4', '초5~6': '5,6'}
AREA = {'L': '듣기', 'S': '말하기', 'R': '읽기', 'W': '쓰기'}
CH = ['뚜루', '빙빙이', '방울이', '홍이', '스미스', '권이']
BANNER = {'듣기': '오늘도 귀 기울여 잘 들었어요! 다음에 또 만나요!', '말하기': '오늘도 또박또박 잘 말했어요! 다음에 또 만나요!',
          '읽기': '오늘도 또박또박 잘 읽었어요! 다음에 또 만나요!', '쓰기': '오늘도 바르게 잘 썼어요! 다음에 또 만나요!'}

# ---- 활동 만들기 도우미(원고에서 쓴다). g=(안내 카드 제목, 설명)
def _rng(*k): return random.Random('|'.join(map(str, k)))
def mixed(xs, avoid):  # avoid와 다른 순서로 섞기
    xs = list(xs); r = _rng(*xs)
    for _ in range(50):
        r.shuffle(xs)
        if xs != list(avoid): return xs
    return xs[1:] + xs[:1]

def cards(title, ins, items, g): return dict(type='cards', title=title, ins=ins, items=items, _g=g)

def plain(t):
    """화면 글(<b>·<br> 등) → 읽어 줄 말: 태그를 빼고 줄바꿈은 띄어쓰기로"""
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', re.sub(r'<br\s*/?>', ' ', t))).strip()

def quiz(title, ins, rounds, g, ok=None, bad=None, silent=False, text='잘 듣고 알맞은 것을 눌러 보세요.'):
    """rounds: (말할 내용, 보기, 정답) 또는 (화면 글, 말할 내용, 보기, 정답). 정답은 하나면 문자열, 여럿이면 리스트"""
    R = []
    for r in rounds:
        if len(r) == 3: t, s, o, a = (text if text else r[0]), r[0], r[1], r[2]   # text=None: 상황 글을 화면에도 보인다
        else: t, s, o, a = r
        if len(r) == 4 and t.endswith('?') and plain(t) not in plain(s): s = f'{s} {plain(t)}'   # 화면에 보인 물음도 이어서 읽어 준다
        s = plain(s)
        a = [a] if isinstance(a, str) else list(a)
        R.append(dict(say=dict(text=t, speech=s), options=list(o), answer=a))
    d = dict(type='quiz', title=title, ins=ins, rounds=R,
             ok=ok or '정답이에요! 아주 잘했어요.', bad=bad or ('글을 다시 읽고 알맞은 것을 찾아보세요.' if silent else '다시 잘 듣고 알맞은 것을 찾아보세요.'), _g=g)
    if silent: d['silent'] = True
    return d

def read(title, ins, rounds, g, ok=None, bad=None):
    """읽기 문제: rounds = (화면에 보이는 글·물음, 보기, 정답). 소리는 저절로 나지 않고 스피커를 누르면 읽어 준다"""
    return quiz(title, ins, [(t, plain(t), o, a) for t, o, a in rounds], g, ok, bad, silent=True)

def rec(mode, title, ins, items, g, ask=None):
    d = dict(type='record', mode=mode, title=title, ins=ins, items=items, _g=g)
    if ask: d['ask'] = dict(text=ask, speech=ask)
    return d

def talk(title, ins, rows, g):
    """상황 보고 말하기(녹음): rows = (묻는 말, 예시 답, 그림 또는 None)"""
    return dict(type='record', mode='talk', title=title, ins=ins, asks=[r[0] for r in rows], items=[r[1] for r in rows],
                pics=[r[2] if len(r) > 2 else None for r in rows], _g=g)

def match(title, ins, pairs, g, ok=None, bad=None):
    P = [dict(word=w, img=i) for w, i in pairs]
    return dict(type='match', title=title, ins=ins, pairs=P, right=mixed([p['word'] for p in P], [p['word'] for p in P]),
                ok=ok or '정답이에요! 알맞게 잘 이었어요.', bad=bad or '틀린 줄은 지웠어요. 다시 읽고 이어 보세요.', _g=g)

def trace(title, ins, items, g, mode='trace', ok=None):
    d = dict(type='trace', mode=mode, title=title, ins=ins, items=items, _g=g)
    if mode == 'trace': d['ok'] = ok or '정답이에요! 바르게 잘 따라 썼어요.'
    return d

def order(title, ins, speech, cards_, answer, g, text='잘 듣고 들은 순서대로 놓아 보세요.', ok=None, bad=None):
    C = [dict(id=c, label=c, img=i) for c, i in cards_]
    return dict(type='order', title=title, ins=ins, say=dict(text=text, speech=speech), cards=C, answer=answer,
                ok=ok or '정답이에요! 순서대로 잘 놓았어요.', bad=bad or '다시 듣고 무엇이 먼저인지 생각해 보세요.', _g=g)

def arrange(title, ins, rounds, g, lst=False, silent=False, ok=None, bad=None):
    """rounds: 정답 순서 카드 리스트, 또는 (말·글, 카드 리스트). 카드는 섞어서 보인다"""
    R = []
    for r in rounds:
        if isinstance(r, tuple): say, ans = r
        else: say, ans = None, r
        q = dict(chips=mixed(ans, ans), answer=list(ans))
        if say: q['say'] = dict(text=say, speech=plain(say)) if silent else dict(text='잘 듣고 차례대로 놓아 보세요.', speech=say)
        if lst: q['list'] = True
        R.append(q)
    d = dict(type='arrange', title=title, ins=ins, rounds=R, ok=ok or '정답이에요! 차례대로 잘 놓았어요.',
             bad=bad or ('글을 다시 읽고 차례를 생각해 보세요.' if silent or not any('say' in q for q in R) else '다시 잘 듣고 차례를 생각해 보세요.'), _g=g)
    if silent: d['silent'] = True
    return d

def write(title, ins, rounds, g, ok=None):
    """rounds: dict(q=물음, ex=예시 답, frame=틀(빈칸은 ___), pic=그림, big=여러 줄, speech=읽어 줄 말)"""
    return dict(type='write', title=title, ins=ins, rounds=rounds, ok=ok or '잘 썼어요! 예시 답과 비교해 보고 고쳐 써도 좋아요.', _g=g)
def W(q, ex, frame=None, pic=None, big=False, speech=None):
    d = dict(q=q, ex=ex)
    if frame: d['frame'] = frame
    if pic: d['pic'] = pic
    if big: d['big'] = True
    if speech: d['speech'] = speech
    return d

# ---- 명세 만들기
def prompts(codes):
    out = []
    for it in CUR['items']:
        if it['코드'] in codes:
            out += [m.strip() for m in re.findall(r'"([^"]+)"', it['교사 발문·절차'] or '') if len(m.strip()) > 3]
    return out

def em_html(goal, em):
    h = goal
    for w in em or []: h = h.replace(w, f'<em>{w}</em>', 1)
    ws = h.split(' ')
    if len(ws) >= 3:
        cut = max(1, len(ws) - 2); h = ' '.join(ws[:cut]) + '<br>' + ' '.join(ws[cut:])
    return h

def spec(grade, key, X, idx):
    a, nn = AREA[key[0]], key[1:]
    lid = f'{grade}-{a}-{nn}'
    r = next(x for x in CUR['lessons'] if x['차시 ID'] == lid)
    codes = [c.strip() for c in (r['연계 진단 문항'] or '').replace('·', ',').split(',') if c.strip()]
    acts = X['acts']; assert len(acts) == 4, lid
    title = X.get('title', r['차시명(안)'])
    ws = title.split(' '); th = X.get('cover') or (' '.join(ws[:-1]) + f' <span>{ws[-1]}</span>' if len(ws) > 1 else f'<span>{title}</span>')
    c = lambda i: CH[(idx + i) % len(CH)]
    guide = [dict(title=A['_g'][0], desc=A['_g'][1], char=c(i + 2)) for i, A in enumerate(acts)]
    A = [{k: v for k, v in A.items() if k != '_g'} for A in acts]
    goal = X.get('goal', r['학습 목표(안)'])
    return lid, {
        'meta': dict(id=lid, grade=grade, area=a, level=r['수준'], std=r['성취\n수준'], std_text=r['성취수준(원문)'], codes=codes,
                     diag_prompt=prompts(codes),
                     basis=f"진단 {', '.join(codes)}의 성취수준을 바탕으로 " + ' → '.join(x['title'] for x in A) + ' 순서로 구성.',
                     version='0.9', draft=True, variation=[]),
        'files': [dict(label='학생 활동지', file=f'활동지/{GN[grade]}학년_{a}_{nn}_활동지.hwpx')],
        'book': '학교생활 한국어', 'unit': r['주제'] or '', 'title': title,
        'cover': dict(titleHTML=th, text=X['ctext'], chars=[c(0), c(3)]),
        'goal': dict(text=goal, html=em_html(goal, X.get('em')), char=c(4)),
        'guide': guide, 'acts': A,
        'end': dict(title='수업이 끝났어요!', text=X.get('end') or f"「{title}」 공부를 모두 마쳤어요. 배운 말을 학교에서 써 봐요.",
                    banner=BANNER[a], chars=[c(1), c(2), c(3), c(4), c(5)]),
        'feedbackChars': dict(ok='방울이', bad='뚜루'),
    }

if __name__ == '__main__':
    g = sys.argv[1]; only = set(sys.argv[2:])
    sys.path.insert(0, D); M = importlib.import_module(g)
    for i, (k, X) in enumerate(M.LESSONS.items()):
        if only and k not in only: continue
        lid, S = spec(G[g], k, X, i)
        json.dump(S, open(f'{ROOT}/specs/{lid}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(lid)
