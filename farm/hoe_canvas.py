"""도구 행동 Gemini 캔버스(괭이질, 물뿌리개, 수확, 곡괭이질, 낚시, 도끼질, 아이템 들기, 들고 걷기, 앉기, 검 휘두르기, 낚시 기다리기·당기기, 물고기 낚아 들기, 씨 뿌리기, 먹기·마시기, 피격, 지쳐 쓰러짐). 캐릭터당 한 장, 3줄 × 4방향(정면, 뒷모습, 왼쪽, 오른쪽).

  python farm/hoe_canvas.py [hoe|water|harvest|pick|fish|axe|hold|carry|sit|sword|reel|catch|sow|eat|hurt|faint] [farmerM|farmerF]   (기본: hoe, 두 캐릭터) → canvas/{행동}_{who}.png, _{행동}_{who}.txt

1줄: 기본 몸 대기(기준, 바꾸지 않음) / 2줄: 행동 1프레임 / 3줄: 행동 2프레임.
  hoe: 괭이 들어 올리기 → 내리찍기 / water: 물뿌리개 들기 → 기울여 물 붓기 / harvest: 허리 숙여 작물 잡기 → 뽑아서 가슴 앞에 들기
  pick: 곡괭이 들어 올리기 → 내리찍기 / fish: 낚싯대 뒤로 젖히기 → 앞으로 던지기
  axe: 도끼 어깨 뒤로 젖히기 → 허리 높이로 앞을 내리치기 / hold: 도구가 아닌 물건 들기(정면·뒤 머리 위, 옆 가슴 앞), 2줄 순무 · 3줄 물고기
  carry: 물건 들고 걷기 A → B. 2·3줄 실루엣과 다리 초안은 기본 몸 걷기 A·B에서 가져옴(두 캐릭터, 4방향)
  sit: 의자에 앉기(의자는 그리지 않음) / 바닥에 앉기. 농부F 다리 초안 없음
  sword: 검 머리 위 뒤로 들기 → 앞으로 내려 베기
  reel: 낚싯대 앞으로 내밀고 찌 기다리기 → 입질에 낚싯대 당겨 올리기 (fish 던지기 다음)
  catch: 낚싯줄에 물고기 매달아 들어 올리기 → 한 손에 낚싯대, 한 손에 물고기 들기 (reel 다음)
  sow: 씨 주머니에서 씨 한 줌 쥐기 → 앞 땅에 흩뿌리기
  eat: 2줄 빵 한 입 먹기 · 3줄 병 들고 마시기
  hurt: 맞고 움찔하며 뒤로 젖히기 → 엉덩방아 찧고 어질어질. 농부F 다리 초안 없음
  faint: (새벽 2시 지나) 졸려 휘청 → 바닥에 엎드려 쓰러져 잠듦. 농부F 다리 초안 없음
도구가 16×32 밖으로 나가므로 프레임은 30×42칸, 발 아래 여백 4칸(정면에서 날·물이 발 앞 땅에 닿을 자리).
결과 읽기: python farm/read_hoe.py <결과.png> <farmerM|farmerF> [hoe|water|harvest|pick|fish|axe|hold|carry|sit|sword|reel|catch|sow|eat|hurt|faint]
"""
import sys
import numpy as np
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "farm/sprites"
DIRS = ["front", "back", "left", "right"]
FW, FH, GAP, CELLS, PX, FOOT, H = 30, 42, 1, 128, 16, 4, 29
BODY = {"farmerM": "a bald chibi farm boy base body: light skin, smooth round bald head, barefoot, wearing white briefs only",
        "farmerF": "a bald chibi farm girl base body: light skin, smooth round bald head, barefoot, wearing a plain white sports top and white shorts-style briefs only"}
WALK_STANCE = ("following the character's own walk cycle: in rows 2 and 3 of every column the gray silhouette is the walking pose "
               "and the lower legs and feet are already drawn as a guide (row 2 the first step, row 3 the second step); keep those legs exactly "
               "where they are and draw the rest of the body and the item so that it connects to them. ")
STANCE = {"farmerM": "and stay apart about the same as in row 1. ",
          "farmerF": ("and keep the girl's stance: in rows 2 and 3 of the facing-front and facing-back columns, her lower legs and feet "
                      "are already drawn as a guide; keep them exactly where they are: straight legs going straight down, not spread in an A shape, "
                      "the two feet side by side with exactly ONE empty cell between them. Draw the rest of her body and the tool so that it connects "
                      "to those legs (the knees may bend very slightly). In the side views her feet stay close together under the body, "
                      "one foot only about 2 cells ahead of the other, not a wide lunge. ")}
LEG_ROWS, LEG_GAP = 5, 1   # 농부F 정면·뒷모습: 대기 그림 아래 5줄(종아리·발)을 오른쪽 다리만 1칸 밀어 발 사이 1칸
ACTION = {
    "hoe": {"tool": "hoe", "no": "soil, dirt clods, motion lines",
            "do": ("using a farming hoe to till the soil, a two-frame hoeing animation, facing the same way as the frame at the top of its column. "
                   "The hoe has a straight brown wooden handle about 11 cells long and a small gray metal blade at a right angle to the handle; "
                   "the character holds the handle with both hands. "
                   "Row 2 (wind-up): the hoe is lifted high, both hands up above the head, the blade up in the air above and behind the head, "
                   "the body leaning slightly back. "
                   "Row 3 (strike): the hoe is swung down hard, the arms reach forward and down, the blade digs into the ground just in front of the feet, "
                   "the body leans forward and the knees bend a little. "
                   "Facing front, the blade is lifted straight above the head in row 2 and lands on the ground just below and in front of the feet in row 3. "
                   "Facing back, the blade is lifted above the head in row 2 and in row 3 it lands on the ground beyond the character, partly hidden by the body. "
                   "Facing left and facing right, the blade swings in an arc from behind the head (row 2) to the ground in front of the toes (row 3); ")},
    "water": {"tool": "watering can", "no": "soil, puddles, splashes, sparkles, motion lines",
              "do": ("watering the soil with a watering can, a two-frame watering animation, facing the same way as the frame at the top of its column. "
                     "The watering can is a small round light blue-gray metal can about 7 cells wide and 6 cells tall, with a long thin spout and a handle on top; "
                     "the character holds the handle with one hand and steadies the can with the other hand. "
                     "Row 2 (lift): the can is held level in front of the belly, arms bent, the spout pointing forward, no water yet. "
                     "Row 3 (pour): the can is tilted forward and down, the spout points at the ground, and a short stream of light blue water drops "
                     "falls from the spout to the ground in front of the feet; the body leans forward a little. "
                     "Facing front, the can is held in front of the belly with the spout toward the viewer, and in row 3 the water falls just below and in front of the feet. "
                     "Facing back, the can is mostly hidden by the body, only the spout and an edge of the can show beside the body, "
                     "and in row 3 the water falls on the ground beyond the character. "
                     "Facing left and facing right, the can is held in front of the body with the spout pointing forward, and in row 3 the water falls in front of the toes; ")},
    "pick": {"tool": "pickaxe", "no": "rocks, stones, debris, sparks, dust, motion lines",
             "do": ("swinging a pickaxe to break stone, a two-frame mining animation, facing the same way as the frame at the top of its column. "
                    "The pickaxe has a straight brown wooden handle about 11 cells long and a gray metal head about 9 cells wide, "
                    "slightly curved, with a sharp point on both ends, set across the top of the handle like a T; "
                    "the character holds the lower end of the handle with both hands. "
                    "Row 2 (wind-up): the pickaxe is lifted high, both hands up above the head, the head of the pickaxe up in the air above and behind the head, "
                    "the body leaning slightly back. "
                    "Row 3 (strike): the pickaxe is swung down hard, the arms reach forward and down, one point of the pickaxe head hits the ground just in front of the feet, "
                    "the body leans forward and the knees bend a little. "
                    "Facing front, the pickaxe head is lifted straight above the head in row 2, seen end-on as a wide curved bar, "
                    "and in row 3 it hits the ground just below and in front of the feet. "
                    "Facing back, the pickaxe head is lifted above the head in row 2 and in row 3 it hits the ground beyond the character, partly hidden by the body. "
                    "Facing left and facing right, the pickaxe swings in an arc from behind the head (row 2) to the ground in front of the toes (row 3), "
                    "its curved head seen from the side with one point down; ")},
    "fish": {"tool": "fishing rod", "no": "water, waves, fish, splashes, ripples, motion lines",
             "do": ("casting a fishing rod, a two-frame casting animation, facing the same way as the frame at the top of its column. "
                    "The fishing rod is a thin straight brown rod about 10 cells long with a small reel near the handle; "
                    "a thin light gray fishing line hangs from its tip with a small red-and-white bobber at the end. "
                    "The character holds the handle with both hands. "
                    "Row 2 (wind-up): the rod is swung back over the shoulder, both hands up beside the head, the rod tip up in the air behind the head, "
                    "the line and bobber hanging short from the tip, the body leaning slightly back. "
                    "Row 3 (cast): the rod is swung forward, the arms reach forward at chest height, the rod points forward and up at about 45 degrees, "
                    "and the line hangs down from the tip with the bobber near the ground in front of the character; the body leans forward a little. "
                    "Facing front, the rod tip is up behind the head in row 2, and in row 3 the rod points toward the viewer, seen short, "
                    "with the bobber hanging just below and in front of the feet. "
                    "Facing back, the rod tip is up above the head in row 2 and in row 3 the rod points away beyond the character, partly hidden by the body. "
                    "Facing left and facing right, the rod swings from behind the head (row 2) to pointing forward in front of the body (row 3), "
                    "the line hanging from its tip in front of the toes; ")},
    "axe": {"tool": "axe", "no": "trees, logs, wood chips, debris, motion lines",
            "do": ("chopping wood with an axe, a two-frame chopping animation, facing the same way as the frame at the top of its column. "
                   "The axe has a straight brown wooden handle about 10 cells long and a gray metal blade about 4 cells wide and 4 cells tall "
                   "on one side of the top of the handle; the character holds the lower end of the handle with both hands. "
                   "Row 2 (wind-up): the axe is swung back over one shoulder, both hands up beside the head, the blade up in the air behind the head, "
                   "the body twisting and leaning slightly back. "
                   "Row 3 (chop): the axe is swung forward and down hard, the arms reach straight forward at waist height, "
                   "the handle points forward and the blade is in front of the body at waist height, its sharp edge facing forward, "
                   "as if biting into a tree trunk just in front of the character (the tree itself is not drawn); the body leans forward a little. "
                   "Facing front, the blade is up behind one shoulder in row 2, and in row 3 the axe points toward the viewer, seen short, "
                   "with the blade in front of the belly. "
                   "Facing back, the blade is up above one shoulder in row 2 and in row 3 the axe points away beyond the character, mostly hidden by the body. "
                   "Facing left and facing right, the axe swings from behind the head (row 2) to straight forward at waist height in front of the body (row 3); ")},
    "hold": {"tool": "held item", "no": "sparkles, stars, motion lines",
             "do": ("showing off an item they are holding (not a tool: a crop or a fish), two frames with the same pose but a different item, "
                    "facing the same way as the frame at the top of its column. "
                    "Row 2: the item is a turnip, a round white root with a purple top, about 4 cells wide, with three green leaves. "
                    "Row 3: the item is a small blue fish about 6 cells long, held lying sideways. "
                    "The pose is the same in rows 2 and 3, standing upright with a happy face: "
                    "facing front and facing back, both arms are raised and the item is held up with both hands just above the top of the head, centered; "
                    "facing left and facing right, the item is held with both hands in front of the chest, a little forward of the body, elbows bent. "
                    "Facing back, the item above the head is fully visible and the arms are seen from behind. "
                    "In the facing-left and facing-right frames, ")},
    "carry": {"tool": "held item", "no": "sparkles, stars, motion lines, dust", "walk": True,
              "do": ("walking while holding an item (not a tool), a two-step walking animation, facing the same way as the frame at the top of its column. "
                     "The item is a turnip, a round white root with a purple top, about 4 cells wide, with three green leaves, the same in both rows. "
                     "The upper body holds the item the same way in rows 2 and 3, with a happy face, and the arms do not swing: "
                     "facing front and facing back, both arms are raised and the turnip is held up with both hands just above the top of the head, centered; "
                     "facing left and facing right, the turnip is held with both hands in front of the chest, a little forward of the body, elbows bent. "
                     "Only the legs walk: row 2 is the first walking step and row 3 is the second step, with the legs swapped. "
                     "In the facing-left and facing-right frames, ")},
    "sit": {"tool": "legs", "no": "chairs, stools, benches, seats, cushions, sparkles, motion lines", "noleg": True,
            "feet": ("The standing silhouettes only show the body size; the sitting body is lower. Nothing is drawn under the character. "
                     "In row 2 the soles of the feet rest on the floor line; in row 3 the bottom and the legs rest on the floor line. "
                     "The knees stay together and the pose is relaxed and modest. "),
            "do": ("sitting down, two sitting poses, facing the same way as the frame at the top of its column. "
                   "Row 2 (sitting on a chair): the character sits on a seat about 6 cells high that is NOT drawn (it will be added later as a separate object), "
                   "so the hips float in the air at seat height: the thighs go forward level, the lower legs hang straight down, "
                   "and the feet rest flat on the floor line; the hands rest on the knees and the back is straight. "
                   "Row 3 (sitting on the ground): the character sits directly on the floor line with the legs stretched out forward together, "
                   "the hands resting on the ground beside the hips, the back straight. "
                   "Facing front, the knees and feet point toward the viewer, the thighs seen short, and in row 3 the legs are seen short coming toward the viewer. "
                   "Facing back, the back and the back of the head are seen, the legs mostly hidden in front of the body. "
                   "Facing left and facing right, the body is seen from the side with the knees and legs pointing forward; ")},
    "sword": {"tool": "sword", "no": "slash arcs, swooshes, sparkles, sparks, motion lines",
              "do": ("swinging a sword, a two-frame slashing animation, facing the same way as the frame at the top of its column. "
                     "The sword is a simple short sword: a straight light gray steel blade about 8 cells long and 1 to 2 cells wide, "
                     "a small brown crossguard and a short brown grip; the character holds the grip with both hands. "
                     "Row 2 (wind-up): the sword is raised up over one shoulder, both hands beside the head, the blade pointing up and back behind the head, "
                     "the body twisting and leaning slightly back. "
                     "Row 3 (slash): the sword is swung forward and down, the arms reach forward at chest height, "
                     "the blade points forward and slightly down in front of the body, the body leaning forward a little. "
                     "Facing front, the blade is up behind one shoulder in row 2, and in row 3 the sword points toward the viewer and down, seen short, in front of the belly. "
                     "Facing back, the blade is up above one shoulder in row 2 and in row 3 the sword points away beyond the character, mostly hidden by the body. "
                     "Facing left and facing right, the sword swings from behind the head (row 2) to pointing forward and slightly down in front of the body (row 3); ")},
    "reel": {"tool": "fishing rod", "no": "water, waves, fish, splashes, ripples, exclamation marks, motion lines",
             "do": ("fishing after the cast, two frames that follow a casting animation, facing the same way as the frame at the top of its column. "
                    "The fishing rod is a thin straight brown rod about 10 cells long with a small reel near the handle; "
                    "a thin light gray fishing line runs from its tip down to a small red-and-white bobber on the ground in front of the character. "
                    "The character holds the handle with both hands. "
                    "Row 2 (waiting): the character stands still and relaxed, holding the rod out in front at waist height, "
                    "the rod pointing forward and a little up, the line hanging slack from the tip down to the bobber resting on the floor line in front of the feet. "
                    "Row 3 (pulling): a fish has bitten: the character pulls the rod up and back with both hands near the chest, "
                    "the rod bent in a curve with its tip pulled down toward the bobber, the line pulled tight and straight down to the bobber, "
                    "the body leaning back a little with the knees slightly bent, a determined face. "
                    "Facing front, the rod points toward the viewer, seen short, and the bobber is just below and in front of the feet. "
                    "Facing back, the rod points away beyond the character, mostly hidden by the body, the bobber hidden beyond the character. "
                    "Facing left and facing right, the rod points forward in front of the body and the bobber is in front of the toes; ")},
    "catch": {"tool": "fishing rod and fish", "no": "water, waves, splashes, ripples, sparkles, stars, motion lines",
              "do": ("landing a fish after fishing, two frames that follow pulling the rod, facing the same way as the frame at the top of its column. "
                     "The fishing rod is a thin straight brown rod about 10 cells long with a small reel near the handle and a thin light gray fishing line. "
                     "The fish is a small blue fish about 6 cells long with a lighter belly. "
                     "Row 2 (lifted out): the character holds the rod handle with both hands near the chest and the rod points up and forward, "
                     "the line hangs short from the rod tip and the fish dangles from the end of the line in front of the character, about at head height, "
                     "the character looking at the fish, surprised and happy. "
                     "Row 3 (showing the catch): the character holds the rod in one hand, resting upright against the shoulder behind, "
                     "and holds the fish in the other hand in front of the chest, the fish lying sideways, with a big happy smile. "
                     "Facing front, the fish dangles beside the face, not covering it, in row 2 and is held in front of the chest in row 3, the rod rising behind one shoulder. "
                     "Facing back, the fish dangles above and beyond the head in row 2 and in row 3 only the tail of the fish shows beside the body, the rod rising over one shoulder. "
                     "Facing left and facing right, the fish dangles in front of the face, a little away from it, in row 2 and is held in front of the chest in row 3, the rod behind the shoulder; ")},
    "sow": {"tool": "seed pouch", "no": "soil, dirt, sprouts, plants, sparkles, motion lines",
            "do": ("sowing seeds by hand, a two-frame sowing animation, facing the same way as the frame at the top of its column. "
                   "The character holds a small light brown cloth seed pouch, about 4 cells wide and 4 cells tall, in one hand at the hip. "
                   "Row 2 (take seeds): the character holds the pouch at the hip with one hand and reaches into it with the other hand to take a pinch of seeds, "
                   "looking down at the pouch, the body upright. "
                   "Row 3 (scatter): the character bends forward a little and swings the free hand forward and down in front of the body, palm open, "
                   "and a few tiny pale yellow seeds (single cells) fall from the hand toward the ground in front of the feet; the pouch stays at the hip. "
                   "Facing front, the throwing hand reaches toward the viewer and the seeds fall just below and in front of the feet. "
                   "Facing back, the throwing hand reaches away beyond the character, mostly hidden by the body, and the seeds are hidden too. "
                   "Facing left and facing right, the throwing hand swings forward in front of the body and the seeds fall in front of the toes; ")},
    "eat": {"tool": "food and bottle", "no": "crumbs, drops, steam, hearts, sparkles, motion lines",
            "do": ("eating and drinking, two frames with different items, facing the same way as the frame at the top of its column. "
                   "Row 2 (eating): the character holds a small round brown bread roll, about 4 cells wide, with both hands up at the mouth, "
                   "taking a bite, the eyes closed happily, the elbows bent and the body upright. "
                   "Row 3 (drinking): the character holds a small glass bottle with a light blue drink, about 3 cells wide and 5 cells tall, "
                   "in one hand at the mouth, tipped up, the head tilted back a little, the other hand resting at the side. "
                   "Facing front, the bread is in front of the mouth below the eyes in row 2, and in row 3 the bottle is at the mouth, its bottom tipped up toward the viewer. "
                   "Facing back, the back of the head is seen, the hands and the bread are hidden in front of the face in row 2, "
                   "and in row 3 only the bottom of the bottle shows above one side of the head, the head tilted back. "
                   "Facing left and facing right, the bread or the bottle is held at the mouth in front of the face; ")},
    "hurt": {"tool": "arms", "change": "only the pose and the facial expression change. ", "no": "stars, birds, sweat drops, blood, impact bursts, sparkles, motion lines", "noleg": True,
             "feet": ("In row 2 the feet stay on the floor line, a little apart. "
                      "In row 3 the bottom and the legs rest on the floor line; the standing silhouette there only shows the body size. "
                      "The pose is cartoonish and harmless, with no wounds. "),
             "do": ("getting hurt, two frames, facing the same way as the frame at the top of its column. "
                    "Row 2 (hit): the character has just been hit from the front and flinches backward: the upper body and head jerk back, "
                    "both arms fly up and out a little, the eyes are squeezed shut, the mouth open in an 'ouch' face, the knees slightly bent. "
                    "Row 3 (knocked down): the character has fallen and sits on the ground, leaning back on both hands behind the hips, "
                    "the legs stretched out forward, dazed, with spiral or cross-shaped eyes. "
                    "Facing front, the body leans back away from the viewer in row 2, and in row 3 the legs point toward the viewer, seen short. "
                    "Facing back, the head and back tip back toward the viewer in row 2, and in row 3 the back and the back of the head are seen, the legs hidden in front of the body. "
                    "Facing left and facing right, the body leans back away from the facing direction in row 2, and in row 3 the legs stretch out forward along the floor; ")},
    "faint": {"tool": "body", "change": "only the pose and the facial expression change. ",
              "no": "Zzz letters, bubbles, stars, sweat drops, pillows, beds, blankets, sparkles, motion lines", "noleg": True,
              "feet": ("In row 2 the feet stay on the floor line, a little apart. "
                       "In row 3 the body lies on the floor line; the standing silhouette there only shows the body size. "
                       "The lying body stays inside its frame, about as long as the standing character is tall or a little shorter. "),
              "do": ("too tired late at night, two frames, facing the same way as the frame at the top of its column. "
                     "Row 2 (exhausted): the character can barely stand: half-closed sleepy eyes, the head drooping forward, "
                     "the shoulders slumped, both arms hanging limp, the knees slightly bent, swaying a little to one side. "
                     "Row 3 (collapsed): the character has fallen asleep on the ground, lying face down flat on the floor line, "
                     "the arms loose beside the head, the eyes closed, peaceful. "
                     "Facing front, the character sways toward the viewer in row 2, and in row 3 lies face down with the head toward the viewer "
                     "and the body and legs stretching back up the frame behind the head, seen from above at a slant. "
                     "Facing back, the back of the head and the slumped back are seen in row 2, and in row 3 the character lies face down "
                     "with the head away from the viewer and the feet toward the viewer, seen from above at a slant. "
                     "Facing left and facing right, the character sways forward in row 2, and in row 3 lies face down along the floor line "
                     "with the head toward the facing direction and the feet behind; ")},
    "harvest": {"tool": "turnip", "no": "soil, dirt clods, sparkles, motion lines",
                "do": ("harvesting a crop by hand, a two-frame harvesting animation, facing the same way as the frame at the top of its column. "
                       "The crop is a turnip: a round white root with a purple top, about 4 cells wide, with three green leaves about 3 cells tall. "
                       "Row 2 (grab): the character bends forward at the waist, keeping the legs straight, and reaches down with both hands "
                       "to grab the turnip's leaves; the turnip is still in the ground just in front of the feet, only its leaves and purple top showing. "
                       "Row 3 (pull up): the character stands up straight again and holds the pulled-up turnip with both hands in front of the chest, "
                       "the whole root and leaves visible, with a happy face. "
                       "Facing front, the head and shoulders dip toward the viewer in row 2 and the hands reach the turnip just below and in front of the feet; "
                       "in row 3 the turnip is held in front of the chest. "
                       "Facing back, the back bends forward and the head dips in row 2, the turnip hidden beyond the character; "
                       "in row 3 only the turnip's leaves show above the shoulder or beside the body. "
                       "Facing left and facing right, the body folds forward over the turnip in front of the toes in row 2, and in row 3 the turnip "
                       "is held in front of the chest, a little forward of the body; ")},
}


GHOST = (178, 178, 192)
FLOOR = (90, 90, 110)


def checker(n, light, dark):
    yy, xx = np.mgrid[0:n, 0:n]
    return np.where(((xx + yy) % 2 == 0)[..., None], np.array(light, np.uint8), np.array(dark, np.uint8)).astype(np.uint8)


def prep(who, act="hoe"):
    A = ACTION[act]
    name = f"{act}_{who}"
    w, h = 4 * FW + 3 * GAP, 3 * FH + 2 * GAP
    x0, y0 = (CELLS - w) // 2, (CELLS - h) // 2
    rects = [(x0 + c * (FW + GAP), y0 + r * (FH + GAP), FW, FH) for r in range(3) for c in range(4)]
    img = checker(CELLS, (255, 64, 255), (200, 0, 200))       # gcanvas.py와 같은 색 (scipy 없이 그림)
    gray = checker(CELLS, (235, 235, 235), (205, 205, 205))
    for x, y, fw, fh in rects:
        img[y:y + fh, x:x + fw] = gray[y:y + fh, x:x + fw]
    for i, (x, y, fw, fh) in enumerate(rects[:4]):
        spr = np.asarray(Image.open(REF / f"{who}_base_idle_{DIRS[i]}.png").convert("RGBA"))
        ys, xs = np.where(spr[..., 3] > 0)
        spr = spr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        sh, sw = spr.shape[:2]
        px, py = x + fw // 2 - sw // 2, y + fh - FOOT - sh
        m = spr[..., 3] > 0
        img[py:py + sh, px:px + sw][m] = spr[..., :3][m]
        for r in (1, 2):
            img[y + r * (FH + GAP) + fh - FOOT, x:x + fw] = FLOOR
        if A.get("walk"):   # 들고 걷기: 2·3줄은 기본 몸 걷기 A·B 실루엣 + 아래 LEG_ROWS+1줄 다리
            bx, by = xs.min(), ys.min()
            for r, fr in ((1, "walkA"), (2, "walkB")):
                wk = np.asarray(Image.open(REF / f"{who}_base_{fr}_{DIRS[i]}.png").convert("RGBA"))
                wm = wk[..., 3] > 0
                floor = np.where(wm)[0].max() + 1
                oy, ox = py + r * (FH + GAP) - by, px - bx
                for yy, xx in zip(*np.where(wm)):
                    img[oy + yy, ox + xx] = wk[yy, xx, :3] if yy >= floor - LEG_ROWS - 1 else GHOST
            continue
        for r in (1, 2):
            gy = py + r * (FH + GAP)
            img[gy:gy + sh, px:px + sw][m] = GHOST
        if who == "farmerF" and DIRS[i] in ("front", "back") and not A.get("noleg"):
            legs = spr[sh - LEG_ROWS:]
            half = sw // 2
            for r in (1, 2):
                ly = py + r * (FH + GAP) + sh - LEG_ROWS
                for part, dx in ((legs[:, :half], 0), (legs[:, half:], half + LEG_GAP)):
                    mm = part[..., 3] > 0
                    img[ly:ly + LEG_ROWS, px + dx:px + dx + part.shape[1]][mm] = part[..., :3][mm]
    text = (f"The attached image is a pixel art canvas: a {CELLS} x {CELLS} grid of square cells, each cell exactly {PX} x {PX} px, "
            f"drawn as a magenta checkerboard so that every cell is visible. It has 12 light gray frames of {FW} x {FH} cells in 3 rows of 4: "
            "the columns are facing front (toward the viewer), facing back (away from the viewer), facing left and facing right. "
            f"Row 1 shows a game character standing still, {H} cells tall; each of its art pixels is one checker cell. "
            f"The character is {BODY[who]}. "
            "In rows 2 and 3, each frame has a flat pale gray silhouette of the " + ("walking" if A.get("walk") else "standing") + " character, at the same place and size as in row 1, "
            "and a dark gray floor line 4 cells above the bottom of the frame: the silhouette shows the body size and where the character stands, "
            "and the soles of the feet rest on the row just above the floor line, exactly like in row 1. "
            "Draw this canvas again: keep row 1 exactly as it is, and in rows 2 and 3 draw the same character " + A["do"] +
            "the facing-left frames show the same motion as the facing-right frames, turned the other way, but the light still comes from the left. "
            + (A["feet"] if A.get("feet") else ("The grounded foot stays on the floor line, on the same row as the feet in row 1, " if A.get("walk") else "The feet stay planted on the floor line, on the same row as the feet in row 1, ") + (WALK_STANCE if A.get("walk") else STANCE[who])) + "The head stays the same size as in row 1. " +
            "The character keeps the same size, proportions, head size, face, skin color and palette as in row 1; " + A.get("change", "only the arms, the lean and the " + A["tool"] + " change. ") +
            "The bodies are simple cute chibi game bodies, not detailed, modest and non-sexual. "
            "Keep the same lighting as row 1: front and back views are lit from the front (left and right sides shaded the same); "
            "side views are lit from the left, so the right side of the body" + (" and of each limb" if A.get("change") else ", of each limb and of the " + A["tool"]) + " is darker. " +
            "Everything stays inside its own gray frame. The silhouettes and floor lines do not appear in the result. "
            "Every art pixel is exactly ONE checker cell, aligned to the checkerboard, not smaller and not larger. "
            "In the result, the checkerboard and the gray frames are replaced by one flat solid magenta #FF00FF background. "
            "Same image size, nothing else: no text, labels, numbers, borders, " + A["no"] + ", floor or shadow. "
            "1-cell dark outline, limited palette, no anti-aliasing, no gradients.")
    out = ROOT / "farm/canvas"
    Image.fromarray(np.repeat(np.repeat(img, PX, 0), PX, 1)).save(out / f"{name}.png", optimize=True)
    (out / f"_{name}.txt").write_text(text, encoding="utf-8")
    print(out / f"{name}.png")


if __name__ == "__main__":
    act = next((a for a in sys.argv[1:] if a in ACTION), "hoe")
    for w in [a for a in sys.argv[1:] if a in BODY] or list(BODY):
        prep(w, act)
