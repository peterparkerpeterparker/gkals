"""내 캐릭터 데스크톱 펫 (2단계: 테두리 없는 빈 펫 창)

- 화면 오른쪽 아래(작업 표시줄 바로 위)에 200x200 투명 창을 띄운다.
- 항상 맨 위에 있다.
- 왼쪽 버튼으로 끌어 옮긴다.
- 오른쪽 클릭 메뉴의 "끝내기"로 끈다.
- 아직 그림이 없어서 임시 동그라미를 그린다.
"""
import sys

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QApplication, QMenu, QWidget

PET_SIZE = 200  # 펫 창 가로·세로 (픽셀)
MARGIN = 16     # 화면 오른쪽 끝에서 띄울 거리 (픽셀)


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
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(40, 40, 40), 6))
        p.setBrush(QColor(120, 220, 200))  # 임시 민트색 동그라미
        p.drawEllipse(10, 10, PET_SIZE - 20, PET_SIZE - 20)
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
