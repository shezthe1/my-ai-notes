# 렌더한 사물 이미지(2배 해상도)를 투명 여백만 잘라 webp로 저장
# python3 tools/normalize.py <렌더 폴더> assets/objects
import sys
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]
NAMES={'book':'book','ruler':'ruler','paper':'drawing_paper','scissors':'scissors','glue':'glue',
       'eraser':'eraser','pencil':'pencil','textbook':'textbook','colored_paper':'colored_paper'}
PAD=32  # 물건 둘레 여백(2배 해상도 기준, 화면에서는 16px)
for raw,name in NAMES.items():
    im=Image.open(f'{src}/{raw}_raw.png').convert('RGBA')
    x0,y0,x1,y1=im.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox()
    im=im.crop((max(0,x0-PAD),max(0,y0-PAD),min(im.width,x1+PAD),min(im.height,y1+PAD)))
    im.save(f'{dst}/{name}.webp','WEBP',quality=90,method=6);print(name,im.size)
