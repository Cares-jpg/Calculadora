from ui.main_window import MainWindow
from PySide6.QtWidgets import QApplication
from styles import qss
import sys

def main() -> int:
    app = QApplication(sys.argv)
    app.setStyleSheet(qss)  
    window = MainWindow()
    window.show()
    return app.exec()

if __name__ == "__main__":
    sys.exit(main())


    