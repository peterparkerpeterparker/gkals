"""내 캐릭터 데스크톱 펫 (4단계: 타자에 맞춰 누르기)

- 화면 오른쪽 아래(작업 표시줄 바로 위)에 200x200 투명 창을 띄운다.
- 항상 맨 위에 있다.
- 왼쪽 버튼으로 끌어 옮긴다.
- 오른쪽 클릭 메뉴의 "끝내기"로 끈다.
- 4칸 그림을 Pillow 로 잘라서, 가만히 있을 때는 왼쪽 위 칸(두 손 듦)을 보여 준다.
- 키를 누를 때마다 오른쪽 위 칸 <-> 왼쪽 아래 칸을 번갈아 보여 준다.

[약속] 어떤 키를 눌렀는지는 저장도 전송도 하지 않고, 몇 번 눌렀는지만 센다.
       pynput 이 넘겨주는 키 값은 받자마자 버리고 쳐다보지도 않는다.
"""
import sys
from pathlib import Path

from PIL import Image
from pynput import keyboard
from PySide6.QtCore import QObject, Qt, QTimer, Signal
from PySide6.QtGui import QImage, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QWidget

PET_SIZE = 200  # 펫 창 가로·세로 (픽셀)
MARGIN = 16     # 화면 오른쪽 끝에서 띄울 거리 (픽셀)
BACK_TO_IDLE_MS = 300  # 키를 멈추고 이만큼(밀리초) 지나면 두 손 든 모습으로

if getattr(sys, "frozen", False):
    # pet.exe 로 묶었을 때: exe 안에 넣어 둔 그림이 임시 폴더(_MEIPASS)에 풀린다
    HERE = Path(sys._MEIPASS)
else:
    # python pet.py 로 켰을 때: pet.py 가 있는 폴더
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


class KeyCounter(QObject):
    """키가 눌렸다는 '사실'만 펫 창에 알려 주는 다리.

    pynput 은 따로 도는 줄(스레드)에서 부르기 때문에,
    Signal 로 펫 창이 사는 줄에 안전하게 넘겨준다.
    """
    pressed = Signal()

    def __init__(self):
        super().__init__()
        # on_press 는 키 값을 넘겨주지만 _ 로 받아서 바로 버린다.
        self.listener = keyboard.Listener(on_press=lambda _: self.pressed.emit())
        self.listener.daemon = True

    def start(self):
        self.listener.start()

    def stop(self):
        self.listener.stop()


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
        self.press_count = 0  # 오늘 누른 횟수 (숫자 하나뿐)
        self.move_to_corner()

        # 잠깐 안 누르면 두 손 든 모습으로 돌아오게 하는 타이머
        self.idle_timer = QTimer(self)
        self.idle_timer.setSingleShot(True)
        self.idle_timer.timeout.connect(lambda: self.show_frame(IDLE))

    def show_frame(self, frame):
        if self.current != frame:
            self.current = frame
            self.update()

    # ---------- 타자 반응 ----------
    def on_key_pressed(self):
        self.press_count += 1
        # 왼손 · 오른손 번갈아: 홀수 번째는 A, 짝수 번째는 B
        self.show_frame(PRESS_A if self.press_count % 2 else PRESS_B)
        self.idle_timer.start(BACK_TO_IDLE_MS)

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
    counter = KeyCounter()
    counter.pressed.connect(pet.on_key_pressed)
    counter.start()
    app.aboutToQuit.connect(counter.stop)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
