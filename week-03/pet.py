"""내 캐릭터 데스크톱 펫 (3단계: 펫 그림 넣기)

- 화면 오른쪽 아래(작업 표시줄 바로 위)에 200x200 투명 창을 띄운다.
- 항상 맨 위에 있다.
- 왼쪽 버튼으로 끌어 옮긴다.
- 오른쪽 클릭 메뉴의 "끝내기"로 끈다.
- 4칸 그림을 Pillow 로 잘라서, 지금은 왼쪽 위 칸(두 손 듦)을 보여 준다.
"""
import sys
from pathlib import Path

from PIL import Image
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QWidget

PET_SIZE = 200  # 펫 창 가로·세로 (픽셀)
MARGIN = 16     # 화면 오른쪽 끝에서 띄울 거리 (픽셀)

HERE = Path(__file__).resolve().parent
# 앞에 있는 그림부터 찾아서 쓴다. 내 얼굴 그림이 없으면 실톡이 그림.
SHEET_PATHS = [HERE / "art" / "sheet.png", HERE / "assets" / "pet_sheet.png"]

# 4칸 그림에서 각 칸의 자리 (줄, 칸)
IDLE = (0, 0)     # 왼쪽 위: 두 손 듦 (가만히)
PRESS_A = (0, 1)  # 오른쪽 위: 한 손으로 누르기
PRESS_B = (1, 0)  # 왼쪽 아래: 다른 손으로 누르기
SLEEP = (1, 1)    # 오른쪽 아래: 졸기 (ZZZ)


def find_sheet():
    for path in SHEET_PATHS:
        if path.exists():
            return path
    raise FileNotFoundError("펫 그림이 없어요: " + ", ".join(map(str, SHEET_PATHS)))


def load_frames(path):
    """4칸 그림을 칸별로 잘라 PET_SIZE 크기의 QPixmap 으로 돌려준다."""
    sheet = Image.open(path).convert("RGBA")
    cell_w, cell_h = sheet.width // 2, sheet.height // 2
    frames = {}
    for row in range(2):
        for col in range(2):
            cell = sheet.crop((col * cell_w, row * cell_h,
                               (col + 1) * cell_w, (row + 1) * cell_h))
            # 눈에 안 보일 만큼 옅은 점(투명도 8 이하)은 완전히 투명하게
            r, g, b, a = cell.split()
            a = a.point(lambda v: 0 if v <= 8 else v)
            cell = Image.merge("RGBA", (r, g, b, a))
            cell = cell.resize((PET_SIZE, PET_SIZE), Image.LANCZOS)
            data = cell.tobytes("raw", "RGBA")
            qimg = QImage(data, PET_SIZE, PET_SIZE, QImage.Format_RGBA8888).copy()
            frames[(row, col)] = QPixmap.fromImage(qimg)
    return frames


class Pet(QWidget):
    def __init__(self):
        super().__init__()
        # 테두리 없음 + 항상 맨 위 + 작업 표시줄에 버튼 안 생김
        self.setWindowFlags(
            Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool
        )
        # 창 배경을 투명하게
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedSize(PET_SIZE, PET_SIZE)
        self.drag_offset = None
        self.frames = load_frames(find_sheet())
        self.current = IDLE
        self.move_to_corner()

    def move_to_corner(self):
        """작업 표시줄을 뺀 화면 영역의 오른쪽 아래로 옮긴다."""
        area = QApplication.primaryScreen().availableGeometry()
        x = area.right() - PET_SIZE - MARGIN + 1
        y = area.bottom() - PET_SIZE + 1
        self.move(x, y)

    # ---------- 그리기 ----------
    def paintEvent(self, event):
        p = QPainter(self)
        p.drawPixmap(0, 0, self.frames[self.current])
        p.end()

    # ---------- 끌어 옮기기 ----------
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_offset = event.globalPosition().toPoint() - self.pos()

    def mouseMoveEvent(self, event):
        if self.drag_offset is not None and event.buttons() & Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_offset)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_offset = None

    # ---------- 오른쪽 클릭 메뉴 ----------
    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.addAction("끝내기", QApplication.quit)
        menu.exec(event.globalPos())


def main():
    app = QApplication(sys.argv)
    pet = Pet()
    pet.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
