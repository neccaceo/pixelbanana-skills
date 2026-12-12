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

if __name__ == '__main__':
    for w in sys.argv[1:]:
        make(w)
