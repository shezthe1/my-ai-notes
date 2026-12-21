# 진단 문항(diag/g12.js)에 쓰인 그림만 PDF에서 뽑은 원본에서 골라 webp로 줄여 저장
# python3 diag/make_img.py <PDF에서 뽑은 그림 폴더(코드_번호.png)>
import re, sys, os
from PIL import Image
src = sys.argv[1]; D = os.path.dirname(os.path.abspath(__file__))
ids = sorted(set(re.findall(r"'([LSRW]-\d-\d-\d_\d+)", open(f'{D}/g12.js', encoding='utf-8').read())))
for i in ids:
    im = Image.open(f'{src}/{i}.png').convert('RGB'); im.thumbnail((520, 520), Image.LANCZOS)
    im.save(f'{D}/img/{i}.webp', 'WEBP', quality=82, method=6)
print(len(ids), 'images')
