import sys
from pathlib import Path
import numpy as np
from PIL import Image

# ── 경로 ──
SP = Path(__file__).resolve().parent / "sprites"
DIRS = ["front", "back", "left", "right"]
FRAMES = ["idle", "walkA", "walkB"]

# ── 색 ──
L = (252, 212, 175)
S = (239, 167, 143)
H = (255, 234, 210)
O = (146, 67, 38)
E = (39, 19, 29)
M = (217, 112, 94)
W = (244, 242, 236)
WS = (200, 200, 212)
K = {'O': O, 'L': L, 'S': S, 'H': H, 'n': E, 'p': M}

TO_L = {(74, 103, 175), (110, 140, 205), (246, 196, 69), (86, 177, 144), (154, 79, 39), (208, 125, 68)}
TO_S = {(47, 70, 134), (37, 113, 84), (107, 52, 27)}
D = (196, 108, 84)
KEEP = {(252, 212, 175), (239, 167, 143), (146, 67, 38), (121, 54, 28)}
NAVY = (28, 60, 77)
TORSO = {(74, 103, 175), (110, 140, 205), (246, 196, 69), (47, 70, 134), (28, 60, 77)}

# ── 머리 ──
HEAD = {
    "front": [
        "................",
        ".....OOOOOO.....",
        "...OOLLLLLLOO...",
        "..OLLHHLLLLLLO..",
        ".OLLHLLLLLLLLLO.",
        ".OLLLLLLLLLLLLO.",
        ".OLLLLLLLLLLLLO.",
        ".OSLLnLLLLnLLSO.",
        ".OSLLnLLLLnLLSO.",
        "..OSLLLppLLLSO..",
        "...OSLLLLLLSO...",
        "....OOSSSSOO....",
    ],
    "right": [
        "................",
        ".....OOOOOO.....",
        "...OOLLLLLLOO...",
        "..OLLHHLLLLLLO..",
        ".OLLHLLLLLLLLLO.",
        ".OLLLLLLLLLLLLO.",
        ".OLLLLSSLLLLLO..",
        ".OLLLSLLSLLnLO..",
        "..OLLSSSLLLnLO..",
        "..OSLLLLLLLLLO..",
        "...OOSLLLLLLO...",
        ".....OSLLLOO....",
    ],
    "back": [
        "................",
        ".....OOOOOO.....",
        "...OOLLLLLLOO...",
        "..OLLHHLLLLLLO..",
        ".OLLHLLLLLLLLLO.",
        ".OLLLLLLLLLLLLO.",
        ".OLLLLLLLLLLLLO.",
        ".OSLLLLLLLLLLSO.",
        ".OSLLLLLLLLLLSO.",
        "..OSLLLLLLLLSO..",
        "...OSSLLLLSSO...",
        "....OOSSSSOO....",
    ],
}
HEAD["left"] = [r[::-1] for r in HEAD["right"]]
HEAD_TOP = 2


def body(src):
    a = np.asarray(Image.open(src).convert("RGBA")).copy()
    h, w = a.shape[:2]
    out = np.zeros_like(a)
    torso = np.zeros((h, w), bool)
    for y in range(h):
        for x in range(w):
            if a[y, x, 3] == 0:
                continue
            c = tuple(int(v) for v in a[y, x, :3])
            torso[y, x] = c in TORSO
            if c in KEEP:
                n = c
            elif torso[y, x] and y < 23:
                n = D if c == NAVY else L
            elif c == NAVY:
                n = D
            elif c in TO_L:
                n = L
            elif c in TO_S:
                n = S
            else:
                n = S
            out[y, x] = (*n, 255)
    alpha = out[..., 3] > 0
    for y in range(h):
        for x in range(w):
            if not alpha[y, x]:
                continue
            edge = any(not (0 <= y + dy < h and 0 <= x + dx < w) or not alpha[y + dy, x + dx]
                       for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)))
            if edge:
                out[y, x, :3] = O
    return out, torso


def paint(out, torso, rows, edge_shade=True):
    for y in rows:
        xs = [x for x in range(out.shape[1]) if torso[y, x] and tuple(out[y, x, :3]) != O]
        for x in xs:
            out[y, x, :3] = WS if (y == rows[0] and edge_shade) else W


def head(out, d):
    out[:HEAD_TOP + len(HEAD[d])] = 0
    for i, r in enumerate(HEAD[d]):
        for x, ch in enumerate(r):
            if ch != '.':
                out[HEAD_TOP + i, x] = (*K[ch], 255)


def make(fr, d, female):
    out, torso = body(SP / f"farmerM_{fr}_{d}.png")
    head(out, d)
    paint(out, torso, [23, 24, 25])
    if female:
        paint(out, torso, [17, 18, 19], edge_shade=False)
    return out


if __name__ == "__main__":
    for who, female in (("farmerM", False), ("farmerF", True)):
        for fr in FRAMES:
            for d in DIRS:
                Image.fromarray(make(fr, d, female)).save(SP / f"{who}_base_{fr}_{d}.png")
