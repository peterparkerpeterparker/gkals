"""실톡이(거미 히어로 펫) 그림 4칸을 만들어 assets/pet_sheet.png 로 저장한다.

2x2 칸: 왼쪽 위 = 두 팔 들기 / 오른쪽 위 = 왼쪽(화면 기준) 팔로 키 누르기
        왼쪽 아래 = 오른쪽 팔로 키 누르기 / 오른쪽 아래 = 두 팔 올리고 졸기
몸 · 얼굴 · 키는 네 칸이 완전히 같고, 팔과 눈만 다르다.
"""
from pathlib import Path
from PIL import Image, ImageDraw

S = 2            # 크게 그린 뒤 줄여서 테두리를 부드럽게
CELL = 512
OUT = Path(__file__).parent / "assets" / "pet_sheet.png"

LINE = (27, 31, 59, 255)      # 두꺼운 외곽선 (진한 남색)
MINT = (63, 208, 182, 255)    # 슈트
NAVY = (44, 56, 110, 255)     # 슈트 무늬
EYE = (255, 166, 43, 255)     # 눈
WHITE = (255, 255, 255, 255)
CHEEK = (255, 128, 160, 255)
KEY_TOP = (250, 246, 236, 255)
KEY_SIDE = (205, 200, 190, 255)
BAND = (150, 160, 175, 255)   # 실 발사 팔찌
W = 10                        # 외곽선 두께


def s(*v):
    return [x * S for x in v]


def ellipse(d, box, fill, w=W):
    d.ellipse(s(*box), fill=fill, outline=LINE, width=w * S)


def body(d, cx):
    # 몸통
    ellipse(d, (cx - 95, 255, cx + 95, 420), MINT)
    # 배 무늬(남색 옆판)
    d.chord(s(cx - 95, 255, cx + 95, 420), 100, 260, fill=NAVY)
    d.chord(s(cx - 95, 255, cx + 95, 420), -80, 80, fill=NAVY)
    ellipse(d, (cx - 95, 255, cx + 95, 420), None)
    # 가슴의 작은 거미 표시
    for dx in (-1, 1):
        for i, dy in enumerate((-14, -4, 6, 16)):
            ex = cx + dx * (30 - abs(i - 1.5) * 4)
            d.line(s(cx + dx * 8, 318 + dy * 0.4, ex, 318 + dy), fill=LINE, width=4 * S)
    d.ellipse(s(cx - 10, 302, cx + 10, 334), fill=LINE)


def key(d, cx):
    # 앞쪽 면
    d.rounded_rectangle(s(cx - 150, 372, cx + 150, 470), radius=26 * S, fill=KEY_SIDE, outline=LINE, width=W * S)
    # 윗면
    d.rounded_rectangle(s(cx - 140, 362, cx + 140, 430), radius=22 * S, fill=KEY_TOP, outline=LINE, width=W * S)
    d.rounded_rectangle(s(cx - 112, 374, cx + 112, 386), radius=6 * S, fill=WHITE)  # 반짝


def arm(d, shoulder, hand):
    (x1, y1), (x2, y2) = shoulder, hand
    d.line(s(x1, y1, x2, y2), fill=LINE, width=46 * S)
    d.line(s(x1, y1, x2, y2), fill=MINT, width=26 * S)
    # 실 발사 팔찌 (손 가까이)
    bx, by = x1 + (x2 - x1) * 0.72, y1 + (y2 - y1) * 0.72
    ellipse(d, (bx - 21, by - 21, bx + 21, by + 21), BAND, w=8)
    ellipse(d, (bx - 7, by - 7, bx + 7, by + 7), NAVY, w=0)
    # 손 (남색 장갑)
    ellipse(d, (x2 - 27, y2 - 27, x2 + 27, y2 + 27), NAVY)


def head(d, cx, sleeping):
    cy = 175
    # 귀처럼 보이는 두 뿔(안테나)
    for dx in (-1, 1):
        ellipse(d, (cx + dx * 78 - 22, cy - 120, cx + dx * 78 + 22, cy - 76), NAVY)
    ellipse(d, (cx - 128, cy - 112, cx + 128, cy + 112), MINT)
    # 이마 남색 띠
    d.chord(s(cx - 128, cy - 112, cx + 128, cy + 112), 205, 335, fill=NAVY)
    ellipse(d, (cx - 128, cy - 112, cx + 128, cy + 112), None)
    # 볼
    for dx in (-1, 1):
        d.ellipse(s(cx + dx * 80 - 18, cy + 42, cx + dx * 80 + 18, cy + 62), fill=CHEEK)
    # 눈
    for dx in (-1, 1):
        ex = cx + dx * 50
        if sleeping:
            d.arc(s(ex - 32, cy - 8, ex + 32, cy + 34), 200, 340, fill=LINE, width=9 * S)
        else:
            ellipse(d, (ex - 34, cy - 30, ex + 34, cy + 36), EYE)
            d.ellipse(s(ex - 16 + dx * 4, cy - 16, ex + 2 + dx * 4, cy + 2), fill=WHITE)
    # 작은 입
    d.arc(s(cx - 14, cy + 40, cx + 14, cy + 62), 20, 160, fill=LINE, width=6 * S)


def cell(pose):
    img = Image.new("RGBA", (CELL * S, CELL * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = 256
    L_SH, R_SH = (cx - 82, 292), (cx + 82, 292)          # 화면 기준 왼쪽/오른쪽 어깨
    L_UP, R_UP = (cx - 168, 150), (cx + 168, 150)        # 높이 든 손
    L_DN, R_DN = (cx - 78, 386), (cx + 78, 386)          # 키 위에 올린 손
    body(d, cx)
    key(d, cx)
    left = L_UP if pose in ("up", "right") else L_DN
    right = R_UP if pose in ("up", "left") else R_DN
    arm(d, L_SH, left)
    arm(d, R_SH, right)
    head(d, cx, sleeping=(pose == "sleep"))
    return img.resize((CELL, CELL), Image.LANCZOS)


def main():
    sheet = Image.new("RGBA", (CELL * 2, CELL * 2), (0, 0, 0, 0))
    # up: 두 팔 위 / left: 왼쪽 팔로 누름 / right: 오른쪽 팔로 누름 / sleep: 졸기
    for i, pose in enumerate(["up", "left", "right", "sleep"]):
        sheet.paste(cell(pose), ((i % 2) * CELL, (i // 2) * CELL))
    OUT.parent.mkdir(exist_ok=True)
    sheet.save(OUT)
    print("저장:", OUT)


if __name__ == "__main__":
    main()
