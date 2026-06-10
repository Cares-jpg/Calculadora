from dataclasses import dataclass
from evaluate import calculate
from PySide6.QtCore import Slot
from PySide6.QtWidgets import QMessageBox
from typing import Callable, TYPE_CHECKING
from .widgets import (NumberLine, HistoryLabel, ButtonsGrid, Button)

if TYPE_CHECKING:
    from main_window import MainWindow

@dataclass
class Calculator():
    left: str | None = None
    op: str | None = None
    right: str | None = None

    @property
    def eq(self) -> str:
        return f'{self.left} {self.op} {self.right}'

    def clear(self) -> None:
        self.left = None
        self.op = None
        self.right = None

    def solve(self) -> str:
        return str(calculate(self.eq))

class CalculatorController():
    def __init__(self,  window: 'MainWindow', line: NumberLine, stack: HistoryLabel, grid: ButtonsGrid, calculator: Calculator) -> None:
        self._line = line
        self._stack = stack
        self._grid = grid
        self._calculator = calculator
        self._window = window
        self.__msg_box = QMessageBox()
        self._result_done = False  
        self.__define_signals()

    def __define_signals(self) -> None:
        for key, button in self._grid.buttons.items():
            match key:
                case 'C':
                    button.clicked.connect(self.__clicked_clear)
                case '⌫':
                    button.clicked.connect(self._line.backspace)
                case '=':
                    button.clicked.connect(self.__clicked_equals)
                case '+'|'-'|'/'|'*'|'^':
                    button.clicked.connect(self.__make_connection(
                        self.__clicked_operator, button.text()))
                case _:
                    my_slot = self.__make_connection(
                        self.__insert_button,
                        button
                    )
                    button.clicked.connect(my_slot)
        self._line.clearTriggered.connect(self.__clicked_clear)
        self._line.powTriggered.connect(self.__clicked_operator)
        self._line.multTriggered.connect(self.__clicked_operator)
        self._line.divTriggered.connect(self.__clicked_operator)
        self._line.minTriggered.connect(self.__clicked_operator)
        self._line.plusTriggered.connect(self.__clicked_operator)
        self._line.eqTriggered.connect(self.__clicked_equals)


    def __make_connection(self, method: Callable, *args) -> Callable:
        @Slot()
        def real_slot() -> None:
            method(*args)
        return real_slot  # type: ignore[return-value]
    
    def __insert_button(self, button: Button) -> None:
        if self._result_done:
            self._line.clear()
            self._result_done = False
        try:
            float(self._line.text() + button.text())
        except ValueError:
            return
        self._line.insert(button.text())
        
    @Slot()
    def __clicked_clear(self) -> None:
        self._stack.clear()
        self._line.clear()
        self._calculator.clear()
        self._result_done = False  

    @Slot()
    def __clicked_equals(self) -> None:
        current_text = self._line.text()
        eq_on_await = self._stack.text()
        if current_text != '' and eq_on_await:
            self._calculator.right = current_text
            answer = self._calculator.solve()

            if answer == 'Cant divide by 0':
                self.__clicked_clear()
                self.__msg_box.critical(self._window, 'Error', answer)
                self._stack.setText(answer)
                return
            
            elif answer == 'Value too high':
                self.__clicked_clear()
                self.__msg_box.critical(self._window, 'Error', answer)
                self._stack.setText(answer)
                return
            
            self._stack.setText(f'{self._calculator.eq} = {answer}')
            self._calculator.left = answer
            self._line.setText(answer)
            self._result_done = True
            
    def __clicked_operator(self, op: str) -> None:
        current_text = self._line.text()

        if self._calculator.op and current_text == '':
            self._calculator.op = op
            self._stack.setText(f'{self._calculator.left} {self._calculator.op} ?')
            return

        if current_text != '':
            self._calculator.left = current_text
            self._calculator.op = op
            self._stack.setText(f'{self._calculator.left} {self._calculator.op} ?')
            self._line.clear()
