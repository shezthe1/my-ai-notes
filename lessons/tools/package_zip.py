"""샘플 차시 배포용 압축 파일 만들기.
사용법(저장소 맨 위에서): python3 lessons/tools/package_zip.py 출력폴더
압축 안: {학년}_{영역}_{차시}_수업화면.html + 활동지/ (+ 지도자료/ 있으면) + 보고용 한 파일 + 사용 방법.txt
수업 화면의 '한글 파일 내려받기'는 같은 폴더의 활동지/·지도자료/를 찾으므로 폴더 구조를 그대로 둔다."""
import sys, os, re, zipfile
out = sys.argv[1]; root = '학교생활한국어_샘플6차시'; L = 'lessons'
README = """학교생활 한국어 · 샘플 6차시

[들어 있는 것]
- ○○_수업화면.html (6개): 차시별 수업 화면. 크롬·엣지로 여세요.
- 활동지/ (6개): 학생 활동지(.hwpx). 한글 2014 이상에서 열립니다.
- 학교생활한국어_보고용.html: 전체 차시 목록(게이트) + 샘플 6차시를 한 파일로 묶은 보고용 화면.

[사용 방법]
1. 압축을 푼 폴더 구조를 그대로 두세요. 수업 화면의 '한글 파일 내려받기'가 같은 폴더의 활동지/ 를 찾습니다.
2. 녹음(말하기·읽기)은 브라우저의 마이크 허용이 필요합니다. 녹음은 화면에서만 다시 듣고 저장하지 않습니다.
3. 교사용 지도 자료(지도자료/)는 아직 들어 있지 않습니다. 만들어지면 같은 이름 규칙으로 추가됩니다.
4. 보고용 한 파일에서 연 수업에서는 '한글 파일 내려받기'가 동작하지 않을 수 있습니다. 활동지는 ○○_수업화면.html 이나 활동지/ 폴더에서 받으세요.
"""
os.makedirs(out, exist_ok=True); zp = f'{out}/{root}.zip'
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(f'{L}/specs')):
        g1, g2, ar, n = re.match(r'초(\d)~(\d)-(.+)-(\d\d)\.json$', f).groups()
        z.write(f'{L}/out/{f[:-5]}.html', f'{root}/{g1},{g2}학년_{ar}_{n}_수업화면.html')
    for f in sorted(os.listdir(f'{L}/files')):
        sub = '지도자료' if '_지도자료' in f else '활동지'
        z.write(f'{L}/files/{f}', f'{root}/{sub}/{f}')
    z.write('gate/학교생활한국어_보고용.html', f'{root}/학교생활한국어_보고용.html')
    z.writestr(f'{root}/사용 방법.txt', README.replace('\n', '\r\n').encode('utf-8-sig'))
print(zp, round(os.path.getsize(zp) / 1e6, 2), 'MB')
