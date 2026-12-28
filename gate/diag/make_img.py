# 진단 문항(diag/g12.js)에 쓰인 그림만, PDF에서 뽑은 원본(코드_번호.png)에서 골라 webp로 저장한다.
# 카드의 파란 테두리와 흰 여백을 잘라 그림만 크게 남긴다.
# python3 diag/make_img.py <PDF에서 뽑은 그림 폴더> [g34|g56]
# 초3~4·초5~6은 학년군 PDF에서 뽑은 그림 폴더를 주고, 그림은 img/34/·img/56/에 저장한다(같은 코드라도 그림이 달라서)
import re, sys, os
import numpy as np
from PIL import Image
src = sys.argv[1]; D = os.path.dirname(os.path.abspath(__file__))
bank = sys.argv[2] if len(sys.argv) > 2 else 'g12'; pre = '' if bank == 'g12' else bank[1:] + '/'
ids = sorted(set(re.findall(r"'" + re.escape(pre) + r"([LSRW]-\d-\d-\d_\d+)", open(f'{D}/{bank}.js', encoding='utf-8').read())))
os.makedirs(f'{D}/img/{pre}', exist_ok=True)

def frame_in(a):
    """카드 테두리(파란 선) 안쪽 영역. 네 변에서 안쪽으로 훑어 처음 만나는 파란 선의 위치(중앙값)를 찾는다."""
    h, w, _ = a.shape; r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    blue = (b > 150) & (b - r > 35) & (r < 220)
    lim = int(min(h, w) * .12)
    def edge(lines, rev):
        pos = []
        for ln in lines:
            ln = ln[::-1] if rev else ln
            k = np.argmax(ln[:lim]) if ln[:lim].any() else -1
            if k >= 0:
                j = k
                while j < lim and ln[j]: j += 1          # 선 두께만큼 지나간다
                pos.append(j)
        return int(np.median(pos)) if len(pos) > len(lines) * .5 else 0
    ys = range(int(h * .3), int(h * .7), 7); xs = range(int(w * .3), int(w * .7), 7)
    L = edge([blue[y] for y in ys], False); R = edge([blue[y] for y in ys], True)
    T = edge([blue[:, x] for x in xs], False); B = edge([blue[:, x] for x in xs], True)
    m = 16
    return (L + m if L else 0, T + m if T else 0, w - R - m if R else w, h - B - m if B else h)

# 같은 문항의 그림은 같은 범위로 자른다(표정·크기 비교 그림이 들쭉날쭉하지 않게)
from collections import defaultdict
crops, boxes, groups = {}, {}, defaultdict(list)
for i in ids:
    im = Image.open(f'{src}/{i}.png').convert('RGB'); im = im.crop(frame_in(np.array(im))); crops[i] = im
    a = np.array(im).astype(int); ys, xs = np.where(a.min(axis=2) < 235)
    boxes[i] = (xs.min(), ys.min(), xs.max(), ys.max()) if len(ys) else (0, 0, im.width, im.height)
    groups[i.split('_')[0]].append(i)
for g, members in groups.items():
    u = (min(boxes[i][0] for i in members), min(boxes[i][1] for i in members), max(boxes[i][2] for i in members), max(boxes[i][3] for i in members))
    for i in members:
        im, p = crops[i], 10
        im = im.crop((max(u[0] - p, 0), max(u[1] - p, 0), min(u[2] + p, im.width), min(u[3] + p, im.height)))
        im.thumbnail((640, 640), Image.LANCZOS)
        im.save(f'{D}/img/{pre}{i}.webp', 'WEBP', quality=84, method=6)
print(len(ids), 'images')
