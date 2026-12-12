import sys, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAB = ROOT / "pixelbanana/lab"
REF = ROOT / "pixelbanana-anim/lab/Test/ref/farm"
DIRS = ["left", "right"]
POSES = ["walk3_L", "walk3"]
FW, FH, GAP, CELLS, PX, FOOT, H = 22, 33, 2, 128, 16, 2, 29
SUBJECT = {"boy": "a farm boy with brown hair, green shirt, blue overalls, brown shoes",
           "girl": "a farm girl with brown bob hair, a red hair ribbon, a red dress, dark brown tights, brown boots"}

# ── 준비 ──
def prep(who):
    name = f"{who}_walkB_side"
    w, h = 2 * FW + GAP, 3 * FH + 2 * GAP
    x0, y0 = (CELLS - w) // 2, (CELLS - h) // 2
    rects = [(x0 + c * (FW + GAP), y0 + r * (FH + GAP), FW, FH) for r in range(3) for c in range(2)]
    guides = [str(REF / f"{who}_idle_{d}.png") for d in DIRS] + [str(REF / f"{who}_walkA_{d}.png") for d in DIRS] + POSES
    subprocess.run([sys.executable, str(LAB / "tools/gcanvas.py"), "make", name, "--cells", f"{CELLS}x{CELLS}", "--px", str(PX),
                    "--rects", ";".join(",".join(map(str, r)) for r in rects), "--guide", ",".join(guides),
                    "--guide-h", str(H), "--foot", str(FOOT)], check=True, cwd=LAB, stdout=subprocess.DEVNULL)
    text = (f"The attached image is a pixel art canvas: a {CELLS} x {CELLS} grid of square cells, each cell exactly {PX} x {PX} px, "
            f"drawn as a magenta checkerboard so that every cell is visible. It has 6 light gray frames of {FW} x {FH} cells in 3 rows of 2: "
            f"the left column faces left, the right column faces right. It shows one game character ({SUBJECT[who]}), {H} cells tall; "
            "each of its art pixels is one checker cell. "
            "Top row: the character standing still. Middle row: the finished first walking step, with one leg forward and the other leg back. "
            "Bottom row: a flat gray placeholder mannequin showing the second walking step, the opposite of the middle row: "
            "the light gray limbs are the near side of the body and the dark gray limbs are the far side. "
            "Draw this canvas again: keep the top and middle rows exactly as they are, and in each bottom frame draw the same character "
            "facing the same way as the frames above it, in the mannequin's pose: the leg that is forward in the middle row is now back, "
            "the leg that is back in the middle row is now forward, and the arms swing the opposite way. "
            "The near leg and near arm are drawn over the body and over the far leg and arm; the far limbs are partly hidden behind the body. "
            "Keep the same lighting as the frames above: light comes from the left, so the right side of the body and of each limb is darker, "
            "exactly as in the top and middle rows; do not move the shading with the legs. "
            "Each bottom character is at the mannequin's place, at the same scale as the characters above, with its feet on the same row as the mannequin's feet. "
            "Every frame shows exactly the same character: the same outfit, colors, proportions, outline and hair; the head and body stay the same as in the frames above, "
            "only the legs and arms move. The mannequins do not appear in the result. "
            "Every art pixel is exactly ONE checker cell, aligned to the checkerboard, not smaller and not larger. "
            "In the result, the checkerboard, the gray frames and the mannequins are replaced by one flat solid magenta #FF00FF background. "
            "Same image size, nothing else: no text, labels, numbers, borders, floor or shadow. 1-cell dark outline, limited palette, no anti-aliasing, no gradients.")
    pf = LAB / "Test/prompts/canvas" / f"_{name}.txt"
    pf.write_text(text, encoding="utf-8")
    print(LAB / "Test/templates/gemini" / f"{name}.png", pf)

if __name__ == "__main__":
    for w in sys.argv[1:] or ["boy", "girl"]:
        prep(w)
