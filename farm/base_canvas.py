import sys, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAB = ROOT / "pixelbanana/lab"
REF = ROOT / "farm/sprites"
DIRS = ["front", "back", "left", "right"]
FW, FH, GAP, CELLS, PX, FOOT, H = 20, 31, 1, 128, 16, 1, 29
SUBJECT = {"farmerM": "a farm boy with brown hair, green shirt, blue overalls, brown shoes",
           "farmerF": "a farm girl with brown bob hair, a red hair ribbon, a red dress, dark brown tights, brown boots"}
BODY = {"farmerM": "white briefs only",
        "farmerF": "a plain white sports top and white shorts-style briefs only"}
POSE = {"idle": "standing still", "walkA": "the first walking step", "walkB": "the second walking step"}

# ── 준비 ──
def prep(fr):
    name = f"base_{fr}"
    whos = list(SUBJECT)
    w, h = 4 * FW + 3 * GAP, 4 * FH + 3 * GAP
    x0, y0 = (CELLS - w) // 2, (CELLS - h) // 2
    rects = [(x0 + c * (FW + GAP), y0 + r * (FH + GAP), FW, FH) for r in range(4) for c in range(4)]
    guides = []
    for who in whos:
        guides += [str(REF / f"{who}_{fr}_{d}.png") for d in DIRS] + [str(REF / f"{who}_base_{fr}_{d}.png") for d in DIRS]
    subprocess.run([sys.executable, str(LAB / "tools/gcanvas.py"), "make", name, "--cells", f"{CELLS}x{CELLS}", "--px", str(PX),
                    "--rects", ";".join(",".join(map(str, r)) for r in rects), "--guide", ",".join(guides),
                    "--guide-h", str(H), "--foot", str(FOOT)], check=True, cwd=LAB, stdout=subprocess.DEVNULL)
    m, f = whos
    text = (f"The attached image is a pixel art canvas: a {CELLS} x {CELLS} grid of square cells, each cell exactly {PX} x {PX} px, "
            f"drawn as a magenta checkerboard so that every cell is visible. It has 16 light gray frames of {FW} x {FH} cells in 4 rows of 4: "
            "the columns are facing front, facing back, facing left and facing right. "
            f"It shows two game characters, each {H} cells tall, {POSE[fr]}; each of their art pixels is one checker cell. "
            f"Row 1: {SUBJECT[m]}. Row 3: {SUBJECT[f]}. "
            "Rows 2 and 4: a rough draft of the character in the row above as a plain base body for dressing up later: "
            f"bald (no hair at all, a smooth round head), barefoot; the boy wears {BODY[m]}, the girl wears {BODY[f]}. "
            "Draw this canvas again: keep rows 1 and 3 exactly as they are, and in each frame of rows 2 and 4 draw a clean version of that base body, "
            "facing the same way as the frame directly above it, in exactly the same pose as the frame directly above it: "
            "the legs, feet, arms and hands are in the same places with the same spread, and the head has the same size, place and face. "
            "Skin is the same light skin color as the faces in rows 1 and 3. The bodies are simple cute chibi game bodies, not detailed, modest and non-sexual. "
            "Keep the same lighting as rows 1 and 3: front and back views are lit from the front (left and right sides shaded the same); "
            "side views are lit from the left, so the right side of the body and of each limb is darker. "
            "Each base body is at the same scale as the character above it, with its feet on the same row as the draft's feet. "
            "Every art pixel is exactly ONE checker cell, aligned to the checkerboard, not smaller and not larger. "
            "In the result, the checkerboard and the gray frames are replaced by one flat solid magenta #FF00FF background. "
            "Same image size, nothing else: no text, labels, numbers, borders, floor or shadow. 1-cell dark outline, limited palette, no anti-aliasing, no gradients.")
    out = ROOT / "farm/canvas"
    (out / f"{name}.png").write_bytes((LAB / "Test/templates/gemini" / f"{name}.png").read_bytes())
    (out / f"_{name}.txt").write_text(text, encoding="utf-8")
    print(out / f"{name}.png")

if __name__ == "__main__":
    for f in [a for a in sys.argv[1:] if a in POSE] or list(POSE):
        prep(f)
