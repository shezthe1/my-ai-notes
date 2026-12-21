"""사내 배포용 사이트 폴더·zip을 만든다(Netlify 드롭 등에 그대로 올림).
게이트(만든 차시만 열림) + 수업 6개 + 활동지 + 클래스 과제 시안(class.html·join.html) + 한국어 진단(diag.html).
실행: python3 gate/make_site.py <출력 폴더> <활동지 폴더> [진단도구 zip]
진단도구 zip(한국어능력진단도구(초등).zip, 약 41MB)은 저장소에 넣지 않는다. 주면 files/ 아래에 넣어 [진단도구 → 파일로 받기]가 받게 한다."""
import os, shutil, sys, zipfile
G = os.path.dirname(os.path.abspath(__file__))
out, sheets = sys.argv[1], sys.argv[2]
tool = sys.argv[3] if len(sys.argv) > 3 else None
name = '학교생활한국어_사이트'
d = os.path.join(out, name)
if os.path.exists(d): shutil.rmtree(d)
os.makedirs(os.path.join(d, 'lessons'))
idx = open(os.path.join(G, 'index.html'), encoding='utf-8').read()
idx = idx.replace('<script src="catalog.js"></script>', '<script>window.ONLY_OPEN=1</script>\n<script src="catalog.js"></script>', 1)
open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(idx)
for f in ['catalog.js', 'class.html', 'join.html', 'class.css', 'ks.js', 'items.js', 'diag.html']:
    shutil.copy(os.path.join(G, f), d)
for sub in ['img', 'vendor', 'diag']:
    shutil.copytree(os.path.join(G, sub), os.path.join(d, sub), ignore=shutil.ignore_patterns('*.py'))
if tool:
    os.makedirs(os.path.join(d, 'files')); shutil.copy(tool, os.path.join(d, 'files', '한국어능력진단도구(초등).zip'))
for f in os.listdir(os.path.join(G, 'lessons')):
    if f.endswith('.html') and f != 'sample.html':
        shutil.copy(os.path.join(G, 'lessons', f), os.path.join(d, 'lessons'))
shutil.copytree(sheets, os.path.join(d, 'lessons', '활동지'))
z = os.path.join(out, name + '.zip')
with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
    for root, _, files in os.walk(d):
        for f in files:
            p = os.path.join(root, f); zf.write(p, os.path.relpath(p, out))
print(z, os.path.getsize(z))
