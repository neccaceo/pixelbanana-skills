import sys, numpy as np
from PIL import Image
from scipy import ndimage

ROOT = __import__('pathlib').Path(__file__).resolve().parent.parent
REF = str(ROOT / 'farm/sprites')
DIRS = ['front', 'back', 'left', 'right']
MAG = np.array([255, 0, 255])

# ── 격자 읽기 ──
def read_grid(src, H=29):
    im = np.asarray(Image.open(src).convert('RGB')).astype(float)
    fg = np.abs(im - MAG).sum(2) >= 120
    fg[int(im.shape[0] * 0.9):, int(im.shape[1] * 0.88):] = False
    ys, xs = np.where(fg)
    Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    lab, n = ndimage.label(fg)
    hs = [s[0].stop - s[0].start for s in ndimage.find_objects(lab) if s[0].stop - s[0].start > 100]
    q0 = max(hs) / H

    def read(p, q, ox):
        nx, ny = int(round((X1 - X0) / p)), int(round((Y1 - Y0) / q))
        cells = np.zeros((ny, nx, 3)); mix = cnt = 0
        for j in range(ny):
            for i in range(nx):
                cy, cx = Y0 + (j + 0.5) * q, X0 + ox + (i + 0.5) * p
                r = im[int(cy - q * .32):int(cy + q * .32), int(cx - p * .32):int(cx + p * .32)].reshape(-1, 3)
                med = np.median(r, 0); cells[j, i] = med
                if np.abs(med - MAG).sum() >= 120:
                    cnt += 1; mix += (np.abs(r - med).sum(1) >= 40).mean()
        return cells, mix / max(cnt, 1)
    q = (Y1 - Y0) / round((Y1 - Y0) / q0)
    best = min(((read(p, q, ox)[1], p, ox) for p in np.arange(q0 * .95, q0 * 1.05, q0 * .004) for ox in (-1.0, 0.0, 1.0)))
    cells, mix = read(best[1], q, best[2])
    print(f'cell {best[1]:.2f}x{q:.2f}px, mixed {mix:.3f}, grid {cells.shape[1]}x{cells.shape[0]}')
    alpha = np.abs(cells - MAG).sum(2) >= 120
    return np.dstack([cells, alpha * 255]).astype(int)

def load(p):
    return np.asarray(Image.open(p).convert('RGBA')).astype(int)

# ── 프레임 자르기 ──
def main(src, who, fr, ref='idle', dst=None, jobs=None):
    jobs = jobs or [(who, ref, dst)]
    g = read_grid(src)
    al = g[..., 3] > 0
    lab, n = ndimage.label(al, structure=np.ones((3, 3)))
    objs = ndimage.find_objects(lab)
    big = [i for i in range(n) if (lab == i + 1).sum() > 60]
    if len(big) != 8 * len(jobs):
        sys.exit(f'{len(big)} figures found, expected {8 * len(jobs)}')
    order = sorted(big, key=lambda i: (objs[i][0].start // 20, objs[i][1].start))
    for j, (who, ref, dst) in enumerate(jobs):
        cut(g, lab, objs, order[8 * j:8 * j + 8], who, fr, ref, dst)


def cut(g, lab, objs, order, who, fr, ref, dst):
    srcs = [f'{REF}/{who}_{d}_raw.png' for d in DIRS] if dst is None else [f'{REF}/{who}_{ref}_{d}.png' for d in DIRS] + [f'{REF}/{dst}_{d}.png' for d in DIRS]
    pal = np.unique(np.concatenate([load(p).reshape(-1, 4) for p in srcs]), axis=0)
    pal = pal[pal[:, 3] > 0][:, :3]
    rowgap = objs[order[4]][0].stop - objs[order[0]][0].stop
    print(who if dst is None else dst)
    for k, d in enumerate(DIRS):
        t, a = objs[order[k]], objs[order[k + 4]]
        idle = load(f'{REF}/{who}_{ref}_{d}.png')
        top = np.zeros_like(idle)
        ys, xs = np.where(idle[..., 3] > 0)
        oy, ox = ys.min() - t[0].start, xs.min() - t[1].start
        tm = lab == order[k] + 1
        for y, x in zip(*np.where(tm)):
            if 0 <= y + oy < 32 and 0 <= x + ox < 16:
                top[y + oy, x + ox] = (*g[y, x, :3], 255)
        m1, m2 = top[..., 3] > 0, idle[..., 3] > 0
        match = ((m1 == m2) & (m1 | m2) & (~m2 | (np.abs(top[..., :3] - idle[..., :3]).sum(2) < 60))).sum() / (m1 | m2).sum()
        out = np.zeros((32, 16, 4), int); drop = 0
        for y, x in zip(*np.where(lab == order[k + 4] + 1)):
            Y, X = y - rowgap + oy, x + ox
            if 0 <= Y < 32 and 0 <= X < 16:
                c = g[y, x, :3]; out[Y, X] = (*pal[((pal - c) ** 2).sum(1).argmin()], 255)
            else:
                drop += 1
        print(f'{d}: top row vs ref {match * 100:.0f}%, {fr} {a[1].stop - a[1].start}x{a[0].stop - a[0].start}, cut off {drop}')
        Image.fromarray(out.astype(np.uint8)).save(f'{REF}/{who}_walk{fr}_{d}.png' if dst is None else f'{REF}/{dst}_{d}.png')

# ── 미리보기 ──
def preview(who):
    rows = [ph for ph in ('idle', 'walkA', 'walkB') if all(__import__('os').path.exists(f'{REF}/{who}_{ph}_{d}.png') for d in DIRS)]
    strips = {ph: np.concatenate([load(f'{REF}/{who}_{ph}_{d}.png') for d in DIRS], 1) for ph in rows}
    sheet = np.concatenate([strips[ph] for ph in rows], 0).astype(np.uint8)
    Image.fromarray(sheet).save(f'{REF}/{who}_walk_sheet.png')
    def onbg(a, k):
        im = Image.fromarray(a.astype(np.uint8)); bg = Image.new('RGBA', (im.width * k, im.height * k), (110, 113, 128, 255))
        bg.alpha_composite(im.resize(bg.size, Image.NEAREST)); return bg
    onbg(sheet, 8).save(f'{REF}/{who}_walk_sheet_x8.png')
    seq = ['idle', 'walkA'] + (['idle', 'walkB'] if 'walkB' in rows else [])
    fr = [onbg(strips[ph], 6).convert('RGB').quantize(64) for ph in seq]
    fr[0].save(f'{REF}/{who}_walk_preview.gif', save_all=True, append_images=fr[1:], duration=220, loop=0)
    print('sheet rows:', ', '.join(rows), '| gif:', ' → '.join(seq))

if __name__ == '__main__':
    if sys.argv[1] == 'preview':
        preview(sys.argv[2])
    elif sys.argv[2] == 'base':
        fr = sys.argv[3]
        whos = ['farmerM', 'farmerF']
        main(sys.argv[1], None, fr, jobs=[(w, fr, f'{w}_base_{fr}') for w in whos])
        for w in whos:
            preview(f'{w}_base')
    else:
        main(sys.argv[1], sys.argv[2], sys.argv[3])
        preview(sys.argv[2])
