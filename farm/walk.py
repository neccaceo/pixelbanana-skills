import sys, json, subprocess, os
from pathlib import Path

LAB = Path("/home/user/pixelbanana-skills/pixelbanana/lab")
REF = Path("/home/user/pixelbanana-skills/pixelbanana-anim/lab/Test/ref/farm")
DIRS = ["front", "back", "left", "right"]
FRAMES = {"A": (["fwalk1", "bwalk1", "walk1_L", "walk1"], "the near leg forward, the far leg back"),
          "B": (["fwalk3", "bwalk3", "walk3_L", "walk3"], "the far leg forward, the near leg back")}
FW, FH, GAP, CELLS, PX, FOOT, H = 22, 33, 2, 128, 16, 2, 29

# ── 준비 ──
def prep(who, subject, fr="A"):
    poses, side = FRAMES[fr]
    name = f"{who}_walk{fr}"
    w = 4 * FW + 3 * GAP
    h = 2 * FH + GAP
    x0, y0 = (CELLS - w) // 2, (CELLS - h) // 2
    rects = [(x0 + c * (FW + GAP), y0 + r * (FH + GAP), FW, FH) for r in range(2) for c in range(4)]
    guides = [str(REF / f"{who}_idle_{d}.png") for d in DIRS] + poses
    subprocess.run([sys.executable, str(LAB / "tools/gcanvas.py"), "make", name, "--cells", f"{CELLS}x{CELLS}", "--px", str(PX),
                    "--rects", ";".join(",".join(map(str, r)) for r in rects), "--guide", ",".join(guides),
                    "--guide-h", str(H), "--foot", str(FOOT)], check=True, cwd=LAB)
    text = (f"The attached image is a pixel art canvas: a {CELLS} x {CELLS} grid of square cells, each cell exactly {PX} x {PX} px, "
            "drawn as a magenta checkerboard so that every cell is visible. It has 8 light gray frames of "
            f"{FW} x {FH} cells in 2 rows of 4. "
            f"The top row holds four finished pixel art views of the same game character ({subject}), {H} cells tall, standing still: "
            "seen from the front, seen from the back, facing left, facing right. Each of their art pixels is one checker cell. "
            "Each frame of the bottom row holds a flat gray placeholder mannequin in a walking step pose. "
            "Draw this canvas again: keep the top row exactly as it is, and in each bottom frame draw the character from the frame directly above it, "
            "seen from the same direction, in the mannequin's pose: one walking step between two standing frames, "
            f"one leg stepping (front and back views: one leg lifted slightly, the opposite arm swinging; side views: {side}, arms swinging opposite). "
            "Each bottom character is at the mannequin's place, at the same scale as the character above it, with its feet on the same row as the mannequin's feet. "
            "Every frame shows exactly the same character: the same outfit, colors, proportions, outline and hair as the top row; only the legs and arms move, "
            "the head and body stay the same as in the frame above. The mannequins do not appear in the result. "
            "Every art pixel is exactly ONE checker cell, aligned to the checkerboard, not smaller and not larger. "
            "In the result, the checkerboard, the gray frames and the mannequins are replaced by one flat solid magenta #FF00FF background. "
            "Same image size, nothing else: no text, labels, numbers, borders, floor or shadow. 1-cell dark outline, limited palette, no anti-aliasing, no gradients.")
    pf = LAB / "Test/prompts/canvas" / f"_{name}.txt"
    pf.parent.mkdir(parents=True, exist_ok=True)
    pf.write_text(text, encoding="utf-8")
    print(LAB / "Test/templates/gemini" / f"{name}.png", pf)

if __name__ == "__main__":
    fr = sys.argv[1] if len(sys.argv) > 1 else "A"
    prep("boy", "a farm boy with brown hair, green shirt, blue overalls, brown shoes", fr)
    prep("girl", "a farm girl with brown bob hair, a red hair ribbon, a red dress, brown boots", fr)
