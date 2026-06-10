from paths import ICON_PATH
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout)
from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from .calculator import Calculator, CalculatorController
from .widgets import (HistoryLabel, NumberLine, ButtonsGrid)

class MainWindow(QMainWindow):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.setWindowTitle('Calculator')  
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.v_layout = QVBoxLayout()
        self.central_widget.setLayout(self.v_layout)
        self.track = HistoryLabel()
        self.line = NumberLine()
        self.buttons_grid = ButtonsGrid()
        self.calculator = Calculator()
        self.controller = CalculatorController(self, self.line, self.track, self.buttons_grid, self.calculator)
        self.v_layout.addWidget(self.track)
        self.v_layout.addWidget(self.line)
        self.v_layout.addLayout(self.buttons_grid)
        QTimer.singleShot(0, self.lock_size)  
        icon = QIcon(str(ICON_PATH))
        self.setWindowIcon(icon)

    def lock_size(self) -> None:
        self.adjustSize()
        self.setFixedSize(self.size())

