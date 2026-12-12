# farm 걷기 프레임

농부M(`farmerM`, 예전 농부)과 농부F(`farmerF`, 예전 보리)의 16×32 걷기 스프라이트. 대기 → A → 대기 → B 순서로 반복합니다.

## 폴더

- `sprites/`: 결과물. `{farmerM,farmerF}_{idle,walkA,walkB}_{front,back,left,right}.png`, 시트, GIF
  - 속옷만 입은 대머리 기본 몸: `{farmerM,farmerF}_base_{idle,walkA,walkB}_{방향}.png`
- `canvas/`: Gemini에 올린 캔버스와 프롬프트

## 스크립트 (저장소 루트에서 실행)

| 명령 | 하는 일 |
|---|---|
| `python farm/walk.py A` 또는 `B` | 대기 4방향 + 걷기 마네킹 캔버스와 프롬프트 생성 → `pixelbanana/lab/Test/templates/gemini/`, `.../prompts/canvas/` |
| `python farm/walk_b_side.py` | 옆모습 B용 3줄 캔버스(대기, 완성 A, B 마네킹) |
| `python farm/read_walk.py <Gemini 결과.png> <farmerM\|farmerF> <A\|B>` | 결과 읽기 → `sprites/`에 프레임 저장, 시트·GIF 갱신 |
| `python farm/read_walk.py preview <farmerM\|farmerF>` | 시트·GIF만 다시 만들기 |
| `python farm/base_body.py` | 농부M 옷 입은 프레임에서 기본 몸(대머리, 속옷) 만들기. 농부F는 상체에 상의 띠를 더하고 다리는 농부F 원래 프레임에서 가져옴 |
| `python farm/base_canvas.py [farmerM\|farmerF] [idle\|walkA\|walkB]` | 기본 몸 Gemini 캔버스(위: 옷 입은 프레임, 아래: 초안) → `canvas/` |
| `python farm/read_walk.py <Gemini 결과.png> <farmerM\|farmerF> base <idle\|walkA\|walkB>` | 기본 몸 결과 읽기 → `sprites/{who}_base_{fr}_{방향}.png` |
| `python farm/front_light.py <farmerM\|farmerF>` | 정면·뒷모습 옷 음영을 정면광(좌우 대칭)으로 |

`walk.py`, `base_canvas.py`는 `PIXELBANANA_WORK=$PWD/pixelbanana/lab/Test` 환경 변수와 함께 실행합니다.

## 규칙

- 옆모습 음영은 빛이 왼쪽에서 오는 고정 규칙(화면 오른쪽 면이 어두움). 걸을 때 음영을 다리 따라 옮기지 않습니다.
- 정면·뒷모습 옷 음영은 정면광(좌우 대칭).
- B는 A와 다리 앞뒤, 팔 흔들기가 반대여야 합니다. Gemini 결과에서 정면 B가 A와 같은 발을 내리면 다시 생성합니다.
