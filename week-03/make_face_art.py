"""내 사진 얼굴로 펫 그림 4칸을 만들어 assets/face_sheet.png 로 저장한다.

쓰는 법:  python make_face_art.py 사진파일경로
- 사진 파일은 작업실에 복사하지 않는다 (공개 저장소라서).
- 몸 · 팔 · 키는 만화로 그리고, 머리 자리에 사진에서 오린 얼굴을 넣는다.
- 오른쪽 아래(졸기) 칸은 사진 위에 감은 눈을 덧그린다.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageStat

S = 2
CELL = 512
OUT = Path(__file__).parent / "assets" / "face_sheet.png"

# 사진에서 얼굴이 있는 곳 (원본 사진 픽셀 기준) — 다른 사진이면 이 숫자를 바꾼다
FACE_OVAL = (0, 460, 1070, 1840)            # 오릴 타원 (왼, 위, 오른, 아래)
EYES = [(555, 585, 810, 765), (0, 860, 215, 1015)]   # 눈 자리 (졸 때 덮을 곳)
SKIN_SAMPLES = [(640, 800, 720, 860), (90, 1060, 170, 1120)]  # 눈 근처 피부색을 가져올 곳

LINE = (27, 31, 59, 255)
SHIRT = (45, 47, 56, 255)
KEY_TOP = (250, 246, 236, 255)
KEY_SIDE = (205, 200, 190, 255)
WHITE = (255, 255, 255, 255)
W = 10

HEAD_W = 240
HEAD_H = round(HEAD_W * (FACE_OVAL[3] - FACE_OVAL[1]) / (FACE_OVAL[2] - FACE_OVAL[0]))
HEAD_BOX = (256 - HEAD_W // 2, 18, 256 + HEAD_W // 2, 18 + HEAD_H)


def s(*v):
    return [x * S for x in v]


def avg_color(img, box):
    return tuple(int(c) for c in ImageStat.Stat(img.crop(box)).mean[:3])


def make_face(photo, sleeping):
    face = photo.crop(FACE_OVAL).convert("RGBA")
    if sleeping:
        for (x1, y1, x2, y2), sample in zip(EYES, SKIN_SAMPLES):
            skin = Image.new("RGBA", face.size, avg_color(photo, sample) + (255,))
            mask = Image.new("L", face.size, 0)
            ox, oy = FACE_OVAL[0], FACE_OVAL[1]
            ImageDraw.Draw(mask).ellipse((x1 - ox, y1 - oy, x2 - ox, y2 - oy), fill=255)
            face = Image.composite(skin, face, mask.filter(ImageFilter.GaussianBlur(22)))
            # 감은 눈 (아래로 볼록한 선)
            d = ImageDraw.Draw(face)
            w, h = x2 - x1, y2 - y1
            d.arc((x1 - ox + w * .12, y1 - oy + h * .05, x2 - ox - w * .12, y2 - oy - h * .2),
                  15, 165, fill=LINE, width=34)
    # 타원으로 오리기
    mask = Image.new("L", face.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, face.size[0] - 1, face.size[1] - 1), fill=255)
    face.putalpha(mask)
    return face.resize((HEAD_W * S, HEAD_H * S), Image.LANCZOS)


def ellipse(d, box, fill, w=W):
    d.ellipse(s(*box), fill=fill, outline=LINE, width=w * S)


def body(d, cx):
    ellipse(d, (cx - 95, 255, cx + 95, 420), SHIRT)


def key(d, cx):
    d.rounded_rectangle(s(cx - 150, 372, cx + 150, 470), radius=26 * S, fill=KEY_SIDE, outline=LINE, width=W * S)
    d.rounded_rectangle(s(cx - 140, 362, cx + 140, 430), radius=22 * S, fill=KEY_TOP, outline=LINE, width=W * S)
    d.rounded_rectangle(s(cx - 112, 374, cx + 112, 386), radius=6 * S, fill=WHITE)


def arm(d, shoulder, hand, skin):
    (x1, y1), (x2, y2) = shoulder, hand
    d.line(s(x1, y1, x2, y2), fill=LINE, width=46 * S)
    d.line(s(x1, y1, x2, y2), fill=skin, width=26 * S)
    # 짧은 소매 (티셔츠)
    mx, my = x1 + (x2 - x1) * .38, y1 + (y2 - y1) * .38
    d.line(s(x1, y1, mx, my), fill=SHIRT, width=30 * S)
    ellipse(d, (x2 - 27, y2 - 27, x2 + 27, y2 + 27), skin)


def cell(pose, face, skin):
    img = Image.new("RGBA", (CELL * S, CELL * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = 256
    L_SH, R_SH = (cx - 82, 292), (cx + 82, 292)
    L_UP, R_UP = (cx - 168, 150), (cx + 168, 150)
    L_DN, R_DN = (cx - 78, 386), (cx + 78, 386)
    body(d, cx)
    key(d, cx)
    arm(d, L_SH, L_UP if pose in ("up", "right") else L_DN, skin)
    arm(d, R_SH, R_UP if pose in ("up", "left") else R_DN, skin)
    img.alpha_composite(face, (HEAD_BOX[0] * S, HEAD_BOX[1] * S))
    ellipse(ImageDraw.Draw(img), HEAD_BOX, None)       # 얼굴 두꺼운 외곽선
    return img.resize((CELL, CELL), Image.LANCZOS)


def main():
    if len(sys.argv) < 2:
        print("쓰는 법: python make_face_art.py 사진파일경로")
        return
    photo = Image.open(sys.argv[1]).convert("RGB")
    skin = avg_color(photo, SKIN_SAMPLES[0]) + (255,)
    awake, asleep = make_face(photo, False), make_face(photo, True)
    sheet = Image.new("RGBA", (CELL * 2, CELL * 2), (0, 0, 0, 0))
    for i, pose in enumerate(["up", "left", "right", "sleep"]):
        sheet.paste(cell(pose, asleep if pose == "sleep" else awake, skin), ((i % 2) * CELL, (i // 2) * CELL))
    OUT.parent.mkdir(exist_ok=True)
    sheet.save(OUT)
    print("saved:", OUT)


if __name__ == "__main__":
    main()
