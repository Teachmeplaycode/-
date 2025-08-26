import os
import sys
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication
main_dir = os.path.dirname(os.path.abspath(__file__))
if main_dir not in sys.path:
    sys.path.insert(0, main_dir)
import my_imports
import Manager
import Geographic
import AI

app = QApplication(sys.argv)
try:
    win = Manager.Create()
    sys.exit(app.exec())
except Exception as e:
    print(f"程序启动失败: {e}")
    sys.exit(1)
