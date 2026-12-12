import sys, shutil, os
import numpy as np
from PIL import Image

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'pixelbanana-anim/lab/Test/ref/farm')
SPLIT = {'boy': 24, 'girl': 26}
SWAP = {'boy': [((74, 103, 175), (47, 70, 134))], 'girl': []}

# ── B 만들기 ──
def make(who):
    for d in ['front', 'back', 'left', 'right']:
        g = f'{R}/{who}_walkB_{d}_gemini.png'
        if not os.path.exists(g):
            shutil.copy(f'{R}/{who}_walkB_{d}.png', g)
        A = np.asarray(Image.open(f'{R}/{who}_walkA_{d}.png')).copy()
        s = SPLIT[who]
        B = A.copy()
        if d in ('front', 'back'):
            B[s:] = A[s:, ::-1]
        else:
            low = A[s - 2:].copy()
            for c1, c2 in SWAP[who]:
                m1 = (low[..., :3] == c1).all(2) & (low[..., 3] > 0)
                m2 = (low[..., :3] == c2).all(2) & (low[..., 3] > 0)
                low[m1, :3] = c2; low[m2, :3] = c1
            B[s - 2:] = low
        Image.fromarray(B).save(f'{R}/{who}_walkB_{d}.png')

if __name__ == '__main__':
    for w in sys.argv[1:]:
        make(w)
