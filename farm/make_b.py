import sys, shutil, os
import numpy as np
from PIL import Image

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pixelbanana-anim/lab/Test/ref/farm')
SPLIT = {'boy': 24, 'girl': 26}
SWAP = {'boy': [((74, 103, 175), (47, 70, 134))], 'girl': []}
ARM_SWAP = {'boy': [((86, 177, 144), (37, 113, 84)), ((239, 167, 143), (252, 212, 175))], 'girl': None}
ARM_ROWS = (15, 24)
ARM_COLS = 4

# ── B 만들기 ──
def make(who):
    for d in ['front', 'back', 'left', 'right']:
        g = f'{R}/{who}_walkB_{d}_gemini.png'
        if not os.path.exists(g):
            shutil.copy(f'{R}/{who}_walkB_{d}.png', g)
        A = np.asarray(Image.open(f'{R}/{who}_walkA_{d}.png')).copy()
        s = SPLIT[who]
        B = A.copy()
        r0, r1 = ARM_ROWS
        if d in ('front', 'back'):
            B[s:] = A[s:, ::-1]
            k = ARM_COLS
            B[r0:r1, :k] = A[r0:r1, 16 - k:][:, ::-1]
            B[r0:r1, 16 - k:] = A[r0:r1, :k][:, ::-1]
        else:
            low = A[s - 2:].copy()
            for c1, c2 in SWAP[who]:
                m1 = (low[..., :3] == c1).all(2) & (low[..., 3] > 0)
                m2 = (low[..., :3] == c2).all(2) & (low[..., 3] > 0)
                low[m1, :3] = c2; low[m2, :3] = c1
            B[s - 2:] = low
            if ARM_SWAP[who] is None:
                G = np.asarray(Image.open(g))
                B[r0:s - 2] = G[r0:s - 2]
            else:
                up = B[r0:r1].copy()
                for c1, c2 in ARM_SWAP[who]:
                    m1 = (up[..., :3] == c1).all(2) & (up[..., 3] > 0)
                    m2 = (up[..., :3] == c2).all(2) & (up[..., 3] > 0)
                    up[m1, :3] = c2; up[m2, :3] = c1
                B[r0:r1] = up
        Image.fromarray(B).save(f'{R}/{who}_walkB_{d}.png')

# ── 다리 음영 ──
LEG_SHADE = {'boy': ((74, 103, 175), (47, 70, 134), 24, 8)}

def shade_legs(img, who, d, far_front=False):
    if who not in LEG_SHADE or d not in ('left', 'right'):
        return img
    light, dark, r0, cx = LEG_SHADE[who]
    out = img.copy()
    for y in range(r0, 32):
        for x in range(16):
            c = tuple(int(v) for v in out[y, x, :3])
            if out[y, x, 3] and c in (light, dark):
                front = x >= cx if d == 'right' else x < cx
                front ^= far_front
                out[y, x, :3] = light if front else dark
    return out

def fix_side(who):
    for d in ('left', 'right'):
        a_orig = f'{R}/{who}_walkA_{d}_orig.png'
        if not os.path.exists(a_orig):
            shutil.copy(f'{R}/{who}_walkA_{d}.png', a_orig)
        A = np.asarray(Image.open(a_orig)).copy()
        B = np.asarray(Image.open(f'{R}/{who}_walkB_{d}.png')).copy()
        r0 = LEG_SHADE[who][2]
        B[r0 - 2:] = A[r0 - 2:]
        Image.fromarray(shade_legs(A, who, d)).save(f'{R}/{who}_walkA_{d}.png')
        Image.fromarray(shade_legs(B, who, d, far_front=True)).save(f'{R}/{who}_walkB_{d}.png')

if __name__ == '__main__':
    for w in sys.argv[1:]:
        make(w)
        if w in LEG_SHADE:
            fix_side(w)
