"""도구 행동(괭이질, 물뿌리개) Gemini 결과 읽기 (numpy·PIL만 사용).

  python farm/read_hoe.py <결과.png> <farmerM|farmerF> [hoe|water|harvest|pick|fish|axe|hold|carry|sit|sword|reel|catch|sow|eat|hurt|faint]   → sprites/{who}_base_{행동}{1,2}_{방향}.png, 시트, GIF
  python farm/read_hoe.py preview <farmerM|farmerF> [hoe|water|harvest|pick|fish|axe|hold|carry|sit|sword|reel|catch|sow|eat|hurt|faint]

결과 이미지 전체를 128×128칸으로 읽고, hoe_canvas.py가 놓은 프레임 위치대로 자릅니다.
1줄(기본 몸 대기)을 기준 그림과 맞춰 보고 가장 잘 맞는 어긋남(±3칸)을 모든 줄에 적용합니다.
출력 프레임은 32×48: 16×32 스프라이트 영역이 (8, 12)에 옵니다. 행동 프레임은 살색 맨 아랫줄을 대기와 맞춥니다.
"""
import sys
import numpy as np
from PIL import Image
from hoe_canvas import ROOT, REF, DIRS, FW, FH, GAP, CELLS, FOOT

MAG = np.array([255, 0, 255])
OW, OH, OX, OY = 32, 48, 8, 12
SKIN = np.array([[252, 212, 175], [239, 167, 143]])
ACT = sys.argv[3] if len(sys.argv) > 3 else "hoe"
FRAMES = [f"{ACT}1", f"{ACT}2"]


def load(p):
    return np.asarray(Image.open(p).convert("RGBA")).astype(int)


def rects():
    w, h = 4 * FW + 3 * GAP, 3 * FH + 2 * GAP
    x0, y0 = (CELLS - w) // 2, (CELLS - h) // 2
    return [[(x0 + c * (FW + GAP), y0 + r * (FH + GAP)) for c in range(4)] for r in range(3)]


def placed(who, d, x, y):
    """기준 그림이 캔버스에 놓인 자리(px, py)와 스프라이트 파일 안 bbox 시작(bx, by)."""
    spr = load(REF / f"{who}_base_idle_{d}.png")
    ys, xs = np.where(spr[..., 3] > 0)
    sh, sw = ys.max() + 1 - ys.min(), xs.max() + 1 - xs.min()
    return x + FW // 2 - sw // 2, y + FH - FOOT - sh, xs.min(), ys.min(), spr


# ── 격자 읽기 ──
def read_cells(src):
    im = Image.open(src).convert("RGB").resize((CELLS * 16, CELLS * 16), Image.NEAREST)
    a = np.asarray(im).astype(int)
    best = None
    for oy in range(-8, 8, 2):
        for ox in range(-8, 8, 2):
            b = np.roll(a, (-oy, -ox), (0, 1)).reshape(CELLS, 16, CELLS, 16, 3)[:, 3:13, :, 3:13]
            med = np.median(b, (1, 3))
            fg = np.abs(med - MAG).sum(-1) >= 120
            mix = (np.abs(b - med[:, None, :, None]).sum(-1) >= 40).mean((1, 3))[fg].mean()
            if best is None or mix < best[0]:
                best = (mix, ox, oy, med)
    mix, ox, oy, med = best
    print(f"phase {ox:+d},{oy:+d} px (of 16), mixed {mix:.3f}")
    alpha = np.abs(med - MAG).sum(-1) >= 120
    return np.dstack([med, alpha * 255]).astype(int)


def main(src, who):
    g = read_cells(src)
    R = rects()
    pal = np.unique(np.concatenate([load(REF / f"{who}_base_idle_{d}.png").reshape(-1, 4) for d in DIRS]), axis=0)
    pal = pal[pal[:, 3] > 0][:, :3]

    def score(dx, dy):
        hit = tot = 0
        for c, d in enumerate(DIRS):
            px, py, bx, by, spr = placed(who, d, *R[0][c])
            m = spr[..., 3] > 0
            ys, xs = np.where(m)
            gy, gx = ys - by + py + dy, xs - bx + px + dx
            ok = (gy >= 0) & (gy < CELLS) & (gx >= 0) & (gx < CELLS)
            got = np.zeros(len(ys), bool)
            got[ok] = (g[gy[ok], gx[ok], 3] > 0) & (np.abs(g[gy[ok], gx[ok], :3] - spr[ys[ok], xs[ok], :3]).sum(-1) < 60)
            hit += got.sum(); tot += len(ys)
        return hit / tot

    s, dx, dy = max((score(dx, dy), dx, dy) for dy in range(-3, 4) for dx in range(-3, 4))
    print(f"{who}: shift {dx:+d},{dy:+d} cells, row 1 vs ref {s * 100:.0f}%")

    extra = []   # 기본 몸 팔레트에 없는 색(괭이 등)은 서로 가까운 것끼리 묶음
    def snap(c):
        dist = ((pal - c) ** 2).sum(1)
        if dist.min() < 40 ** 2:
            return pal[dist.argmin()]
        for e in extra:
            if ((e - c) ** 2).sum() < 30 ** 2:
                return e
        extra.append(c.copy()); return c

    for r, fr in enumerate(FRAMES, 1):
        for c, d in enumerate(DIRS):
            px, py, bx, by, ref = placed(who, d, *R[0][c])
            floor = np.where(ref[..., 3] > 0)[0].max() + 1
            fx, fy = R[r][c]
            out = np.zeros((OH, OW, 4), int); drop = 0
            for y in range(fy, fy + FH):
                for x in range(R[0][c][0], R[0][c][0] + FW):
                    gy, gx = y + dy, x + dx
                    if not (0 <= gy < CELLS and 0 <= gx < CELLS) or g[gy, gx, 3] == 0:
                        continue
                    Y = y - (fy - R[0][c][1]) - py + by + OY
                    X = x - px + bx + OX
                    if 0 <= Y < OH and 0 <= X < OW:
                        out[Y, X] = (*snap(g[gy, gx, :3]), 255)
                    else:
                        drop += 1
            dy_f = skin_bottom(padded(REF / f"{who}_base_idle_{d}.png")) - skin_bottom(out)
            if dy_f:
                out = np.roll(out, dy_f, 0)
                if dy_f > 0:
                    drop += int((out[:dy_f, :, 3] > 0).sum()); out[:dy_f] = 0
                else:
                    drop += int((out[dy_f:, :, 3] > 0).sum()); out[dy_f:] = 0
            ys, xs = np.where(out[..., 3] > 0)
            size = f"{xs.max() + 1 - xs.min()}x{ys.max() + 1 - ys.min()}" if len(ys) else "empty"
            feet = ys.max() + 1 - OY if len(ys) else 0
            print(f"  {fr} {d}: {size}, moved {dy_f:+d} rows to idle floor, lowest pixel {feet - floor:+d} rows vs idle floor, cut off {drop}")
            Image.fromarray(out.astype(np.uint8)).save(REF / f"{who}_base_{fr}_{d}.png")
    print(f"  extra colors (tool etc.): {len(extra)}")


def skin_bottom(a):
    m = (a[..., 3] > 0) & (np.abs(a[..., None, :3] - SKIN[None, None]).sum(-1) < 30).any(-1)
    ys = np.nonzero(m.any(1))[0]
    return ys.max() if len(ys) else 0


# ── 미리보기 ──
def padded(p):
    a = load(p)
    if a.shape[:2] == (OH, OW):
        return a
    out = np.zeros((OH, OW, 4), int); out[OY:OY + 32, OX:OX + 16] = a
    return out


def preview(who):
    rows = ["idle"] + FRAMES
    strips = {ph: np.concatenate([padded(REF / f"{who}_base_{ph}_{d}.png") for d in DIRS], 1) for ph in rows}
    sheet = np.concatenate([strips[ph] for ph in rows], 0).astype(np.uint8)
    Image.fromarray(sheet).save(REF / f"{who}_base_{ACT}_sheet.png")

    def onbg(a, k):
        im = Image.fromarray(a.astype(np.uint8)); bg = Image.new("RGBA", (im.width * k, im.height * k), (110, 113, 128, 255))
        bg.alpha_composite(im.resize(bg.size, Image.NEAREST)); return bg
    onbg(sheet, 8).save(REF / f"{who}_base_{ACT}_sheet_x8.png")
    seq, dur = ["idle"] + FRAMES + FRAMES[1:], [300, 260, 160, 260]
    fr = [onbg(strips[ph], 6).convert("RGB").quantize(64) for ph in seq]
    fr[0].save(REF / f"{who}_base_{ACT}_preview.gif", save_all=True, append_images=fr[1:], duration=dur, loop=0)
    print("sheet rows:", ", ".join(rows), "| gif:", " → ".join(seq))


if __name__ == "__main__":
    if sys.argv[1] == "preview":
        preview(sys.argv[2])
    else:
        main(sys.argv[1], sys.argv[2])
        preview(sys.argv[2])
