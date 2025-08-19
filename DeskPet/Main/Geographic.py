import os
import sys
from PySide6 import *
from PySide6.QtGui import QMovie
from PySide6.QtWidgets import QMenu
from my_imports import *
class GIFcreate(QWidget):
    def __init__(self,windows):
        super().__init__()
        self.is_change_size = False
        self.windows = windows
        current_dir = os.path.dirname(os.path.abspath(__file__))
        assets_path = os.path.join(current_dir, "..", "assets", "People", "GIF0")
        assets_path = os.path.normpath(assets_path)
        self.path = assets_path
        self.gif_files = []
        for filename in sorted(os.listdir(self.path)):
            if filename.lower().endswith(".gif"):
                self.gif_files.append(os.path.join(self.path, filename))
                print("YES")
        self.current_gif_index = 0
        self.label = QLabel()
        layout = QHBoxLayout()
        layout.addWidget(self.label)
        self.setLayout(layout)
        if self.gif_files:
            self.load_gif(self.gif_files[0])
    def load_gif(self, gif_file_path):
        if hasattr(self, 'movie'):
            self.movie.stop()
        self.movie = QMovie(gif_file_path)
        if self.is_change_size:
            self.set_scaled_size(500, 500)
        else:
            self.set_scaled_size(250, 250)
        self.label.setMovie(self.movie)
    def switch_to_gif_by_index(self, index):
        """根据索引切换到指定GIF"""
        if 0 <= index < len(self.gif_files):
            self.current_gif_index = index
            self.load_gif(self.gif_files[self.current_gif_index])
            self.start_animation()
    def start_animation(self):
        if hasattr(self, 'movie'):
            self.movie.start()
    def stop_animation(self):
        if hasattr(self, 'movie'):
            self.movie.stop()
    def gif_sizeW(self):
        return self.movie.currentImage().size().width()
    def gif_sizeH(self):
        return self.movie.currentImage().size().height()
    def scale_watcher(self,size):
        self.is_change_size = size
    def set_scaled_size(self, width, height):
        """设置GIF缩放后的尺寸"""
        if hasattr(self, 'movie'):
            # 设置缩放尺寸
            self.movie.setScaledSize(QSize(width, height))
            # 调整标签大小
            self.label.setFixedSize(width, height)