"""학년군 하나를 한 번에 만든다: 원고 → 명세 → 수업 HTML → 학생 활동지(hwpx) → 게이트 목록.
사용법: python3 tools/make_grade.py g12 [--no-ws]
  1) src/gen.py: src/g12.py 원고로 specs/*.json을 만든다
  2) build.py: specs → out/*.html
  3) render_order.js + worksheet.py: 활동지 → files/{학년}학년_{영역}_{번호}_활동지.hwpx (이미 있는 활동지는 그대로 둔다)
  4) gate/catalog.js: 만든 차시를 open으로 바꾸고 활동 목록·파일 경로를 채운다
  수업을 gate/lessons/에 복사하고 items.js를 다시 만드는 일은 node gate/make_items.js로 따로 한다.
"""
import json, os, re, subprocess, sys, tempfile, importlib
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.dirname(D)
sys.path.insert(0, f'{D}/src')
import gen
g = sys.argv[1]; ws = '--no-ws' not in sys.argv
M = importlib.import_module(g); grade = gen.G[g]
GA = {'듣기': 'L', '말하기': 'S', '읽기': 'R', '쓰기': 'W'}
run = lambda *a: subprocess.run(a, cwd=D, check=True, capture_output=True, text=True)

run('python3', 'src/gen.py', g)
ids = [f"{grade}-{gen.AREA[k[0]]}-{k[1:]}" for k in M.LESSONS]
tmp = tempfile.mkdtemp()
for i, lid in enumerate(ids, 1):
    r = run('python3', 'build.py', f'specs/{lid}.json', f'out/{lid}.html')
    if ws:
        S = json.load(open(f'{D}/specs/{lid}.json', encoding='utf-8'))
        name = os.path.basename(S['files'][0]['file'])
        if not os.path.exists(f'{D}/files/{name}'):
            run('node', 'tools/render_order.js', f'out/{lid}.html', f'{tmp}/{lid}')
            run('python3', 'tools/worksheet.py', f'specs/{lid}.json', f'{tmp}/{lid}', f'files/{name}')
    print(f'{i}/{len(ids)} {lid}', flush=True)

# 게이트 목록
cp = f'{ROOT}/gate/catalog.js'; src = open(cp, encoding='utf-8').read()
pre, body = src.split('=', 1); C = json.loads(body.strip().rstrip(';'))
for c in C:
    if c['id'] in ids:
        S = json.load(open(f"{D}/specs/{c['id']}.json", encoding='utf-8'))
        c['acts'] = [re.sub(r'<br>', ' ', x['title']) + ' — ' + x['desc'] for x in S['guide']]
        c['file'] = f"lessons/{g}-{GA[c['a']]}-{c['id'][-2:]}.html"; c['st'] = 'open'; c['draft'] = True
open(cp, 'w', encoding='utf-8').write(pre + '=' + json.dumps(C, ensure_ascii=False) + ';\n')
print('catalog open:', sum(c['st'] == 'open' for c in C))
