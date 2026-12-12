# farm 걷기·행동 프레임

농부M(`farmerM`, 예전 농부)과 농부F(`farmerF`, 예전 보리)의 16×32 걷기 스프라이트. 대기 → A → 대기 → B 순서로 반복합니다.

## 폴더

- `sprites/`: 결과물. `{farmerM,farmerF}_{idle,walkA,walkB}_{front,back,left,right}.png`, 시트, GIF
  - 속옷만 입은 대머리 기본 몸: `{farmerM,farmerF}_base_{idle,walkA,walkB}_{방향}.png`
  - 기본 몸 도구 행동: `{farmerM,farmerF}_base_{hoe1,hoe2,water1,water2,harvest1,harvest2,pick1,pick2,fish1,fish2,axe1,axe2,hold1,hold2,carry1,carry2,sit1,sit2,sword1,sword2,reel1,reel2,catch1,catch2,sow1,sow2,eat1,eat2,hurt1,hurt2,faint1,faint2}_{방향}.png` (32×48, 16×32 영역이 (8, 12)에 옴. 발은 대기와 같은 줄로 자동 정렬. hoe1 괭이 들기, hoe2 내리찍기, water1 물뿌리개 들기, water2 기울여 붓기, harvest1 숙여 작물 잡기, harvest2 뽑아 들기, pick1 곡괭이 들기, pick2 내리찍기, fish1 낚싯대 젖히기, fish2 던지기, axe1 도끼 젖히기, axe2 내리치기, hold1 순무 들기, hold2 물고기 들기 (도구가 아닌 물건: 정면·뒤 머리 위, 옆 가슴 앞), carry1·carry2 순무 들고 걷기 A·B (실루엣·다리 초안은 기본 몸 걷기에서), sit1 의자에 앉기(의자 없이), sit2 바닥에 앉기, sword1 검 들기, sword2 베기, reel1 찌 기다리기, reel2 낚싯대 당기기, catch1 물고기 매달아 들기, catch2 물고기 손에 들기, sow1 씨 쥐기, sow2 흩뿌리기, eat1 빵 먹기, eat2 병 마시기, hurt1 맞고 움찔, hurt2 엉덩방아, faint1 졸려 휘청, faint2 엎드려 쓰러짐)
- `canvas/`: Gemini에 올린 캔버스와 프롬프트

## 스크립트 (저장소 루트에서 실행)

| 명령 | 하는 일 |
|---|---|
| `python farm/walk.py A` 또는 `B` | 대기 4방향 + 걷기 마네킹 캔버스와 프롬프트 생성 → `pixelbanana/lab/Test/templates/gemini/`, `.../prompts/canvas/` |
| `python farm/walk_b_side.py` | 옆모습 B용 3줄 캔버스(대기, 완성 A, B 마네킹) |
| `python farm/read_walk.py <Gemini 결과.png> <farmerM\|farmerF> <A\|B>` | 결과 읽기 → `sprites/`에 프레임 저장, 시트·GIF 갱신 |
| `python farm/read_walk.py preview <farmerM\|farmerF>` | 시트·GIF만 다시 만들기 |
| `python farm/base_body.py` | 농부M 옷 입은 프레임에서 기본 몸(대머리, 속옷) 만들기. 농부F는 상체에 상의 띠를 더하고 다리는 농부F 원래 프레임에서 가져옴 |
| `python farm/base_canvas.py [idle\|walkA\|walkB]` | 기본 몸 Gemini 캔버스 `canvas/base_{fr}.png`. 4줄: 농부M 옷, 농부M 초안, 농부F 옷, 농부F 초안 |
| `python farm/read_walk.py <Gemini 결과.png> base <idle\|walkA\|walkB>` | 기본 몸 결과 읽기 → 두 캐릭터의 `sprites/{who}_base_{fr}_{방향}.png` |
| `python farm/hoe_canvas.py [hoe\|water\|harvest\|pick\|fish\|axe\|hold\|carry\|sit\|sword\|reel\|catch\|sow\|eat\|hurt\|faint] [farmerM\|farmerF]` | 도구 행동 캔버스 `canvas/{hoe,water,harvest,pick,fish,axe,hold,carry,sit,sword,reel,catch,sow,eat,hurt,faint}_{who}.png`. 캐릭터당 한 장, 3줄: 기본 몸 대기(기준), 행동 1, 행동 2. 프레임 30×42칸, 발 아래 4칸. 2·3줄에는 대기 실루엣과 바닥선을 깔아 발 위치와 몸 크기를 알려 줌. 농부F는 다리를 중간 간격으로 |
| `python farm/read_hoe.py <Gemini 결과.png> <farmerM\|farmerF> [hoe\|water\|harvest\|pick\|fish\|axe\|hold\|carry\|sit\|sword\|reel\|catch\|sow\|eat\|hurt\|faint]` | 도구 행동 결과 읽기 → `sprites/{who}_base_{행동}{1,2}_{방향}.png`, 시트·GIF. numpy·PIL만 사용 |
| `python farm/front_light.py <farmerM\|farmerF>` | 정면·뒷모습 옷 음영을 정면광(좌우 대칭)으로 |

`walk.py`, `base_canvas.py`는 `PIXELBANANA_WORK=$PWD/pixelbanana/lab/Test` 환경 변수와 함께 실행합니다.

## 규칙

- 옆모습 음영은 빛이 왼쪽에서 오는 고정 규칙(화면 오른쪽 면이 어두움). 걸을 때 음영을 다리 따라 옮기지 않습니다.
- 정면·뒷모습 옷 음영은 정면광(좌우 대칭).
- B는 A와 다리 앞뒤, 팔 흔들기가 반대여야 합니다. Gemini 결과에서 정면 B가 A와 같은 발을 내리면 다시 생성합니다.
