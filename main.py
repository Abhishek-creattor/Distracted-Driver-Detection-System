import sys
from PyQt5.QtWidgets import QApplication
from ui_main import LoginWindow

app = QApplication(sys.argv)

window = LoginWindow()
window.show()

sys.exit(app.exec_())
self.setStyleSheet(APP_STYLE)