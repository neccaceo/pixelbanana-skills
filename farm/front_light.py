import sys, os, shutil
import numpy as np
from PIL import Image

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pixelbanana-anim/lab/Test/ref/farm')
CLOTH = {
    'boy': {(74, 103, 175), (47, 70, 134), (110, 140, 205), (28, 60, 77), (86, 177, 144), (37, 113, 84)},
    'girl': {(226, 69, 59), (174, 42, 67), (250, 103, 86), (141, 31, 36), (126, 25, 44), (105, 21, 53)},
}
ROWS = {'boy': (14, 30), 'girl': (14, 26)}

# ── 정면광 ──
def front_light(img, who):
    out = img.copy()
    r0, r1 = ROWS[who]
    cl = CLOTH[who]
    for y in range(r0, r1):
        for x in range(8, 16):
            sx = 15 - x
            if out[y, x, 3] and img[y, sx, 3]:
                c, s = tuple(int(v) for v in img[y, x, :3]), tuple(int(v) for v in img[y, sx, :3])
                if c in cl and s in cl:
                    out[y, x, :3] = s
    return out

if __name__ == '__main__':
    for who in sys.argv[1:]:
        for ph in ('idle', 'walkA', 'walkB'):
            for d in ('front', 'back'):
                p = f'{R}/{who}_{ph}_{d}.png'
                bak = f'{R}/{who}_{ph}_{d}_sidelight.png'
                if not os.path.exists(bak):
                    shutil.copy(p, bak)
                img = np.asarray(Image.open(bak)).copy()
                Image.fromarray(front_light(img, who)).save(p)
