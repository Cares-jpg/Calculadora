from PySide6.QtWidgets import (QPushButton, QLineEdit, QGridLayout, QLabel)
from PySide6.QtCore import QRegularExpression, Qt, Signal
from PySide6.QtGui import QRegularExpressionValidator, QKeyEvent
from dimensions import (FONT_SIZE, MINIMUM_HEIGHT, TEXT_MARGINS)

class NumberLine(QLineEdit):
    clearTriggered = Signal()
    powTriggered = Signal(str)
    multTriggered = Signal(str)
    divTriggered = Signal(str)
    minTriggered = Signal(str)
    plusTriggered = Signal(str)
    eqTriggered = Signal()

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.setStyleSheet(FONT_SIZE)
        self.setMinimumHeight(MINIMUM_HEIGHT)
        self.setTextMargins(*TEXT_MARGINS)
        self.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.setPlaceholderText('0')
        REGEX = QRegularExpression(r"^\d*\.?\d*$")
        validator = QRegularExpressionValidator(REGEX)
        self.setValidator(validator)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        key = event.key()
        match key:
            case Qt.Key.Key_C:
                self.clearTriggered.emit()
            case Qt.Key.Key_AsciiCircum:
                self.powTriggered.emit('^')
            case Qt.Key.Key_Asterisk:
                self.multTriggered.emit('*')
            case Qt.Key.Key_Slash:
                self.divTriggered.emit('/')
            case Qt.Key.Key_Minus:
                self.minTriggered.emit('-')
            case Qt.Key.Key_Plus:
                self.plusTriggered.emit('+')
            case Qt.Key.Key_Enter | Qt.Key.Key_Return:
                self.eqTriggered.emit()
        return super().keyPressEvent(event)

class HistoryLabel(QLabel):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.setAlignment(Qt.AlignmentFlag.AlignRight)

class Button(QPushButton):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        font = self.font()
        font.setPixelSize(30)
        self.setFont(font)
        self.setMinimumSize(75, 75)
        self.setProperty('cssClass', 'specialButton')

class ButtonsGrid(QGridLayout):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._buttons: dict[str, Button] = {}
        self.__gridButtons: tuple[tuple[str, ...], ...] \
            = (
            ('C', '⌫', '^', '/'),
            ('7', '8', '9', '*'),
            ('4', '5', '6', '-'),
            ('1', '2', '3', '+'),
            ('0', '', '.', '='),
        )
        self.__insert_button_grid()

    @property
    def buttons(self) -> dict[str, Button]:
        return self._buttons
    
    def __insert_button_grid(self) -> None:
        for i, row in enumerate(self.__gridButtons):
            for j, column in enumerate(row):
                if column == '':
                    continue
                button = Button(column)
                self._buttons[column] = button
                if column == '0':
                    self.addWidget(button, i, j, 1, 2)
                else:
                    self.addWidget(button, i, j)
