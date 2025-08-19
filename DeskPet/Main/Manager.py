import os
import sys
import random

from PySide6 import *
from PySide6.QtCore import QPropertyAnimation, QEasingCurve, QElapsedTimer
from PySide6.QtGui import QAction, QCursor
from PySide6.QtWidgets import QMenu

from Main import Geographic
from my_imports import *

class Create:
    def __init__(self):
        # 创建主窗口
        self.main_window = QWidget()
        self.main_window.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.main_window.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        # 创建GIF组件
        self.GRP = Geographic.GIFcreate(self.main_window)
        self.GRP.start_animation()
        self.width = self.GRP.gif_sizeW()
        self.height = self.GRP.gif_sizeH()
        # 设置布局
        layout = QHBoxLayout()
        layout.addWidget(self.GRP)
        layout.setContentsMargins(0, 0, 0, 0)
        self.main_window.setLayout(layout)
        # 确保组件填充整个窗口
        self.GRP.setFixedSize(self.width, self.height)
        self.main_window.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.main_window.customContextMenuRequested.connect(self.show_context_menu)
        # 启用鼠标事件处理
        self.main_window.mousePressEvent = self.mousePressEvent
        self.main_window.mouseMoveEvent = self.mouseMoveEvent
        self.main_window.mouseReleaseEvent = self.mouseReleaseEvent
        # 初始化拖动变量
        self.drag_position = None
        # 布尔变量
        self.is_change_size = False
        self.large_size = False
        self.is_dragging = False
        # 添加移动动画相关属性
        self.walk_timer = None
        self.move_timer = QTimer()
        self.move_timer.timeout.connect(self.update_target_position)
        self.move_animation = None
        self.target_x = None
        self.target_y = None
        self.is_walking = False
        self.move_timer = None
        self.look_timer = None
        self.look_timer2 = None
        self.look_single_shot_timer = None
        self.look()
        # 显示窗口
        self.main_window.show()
    def look(self):
        if self.is_dragging:
            if self.look_timer and self.look_timer.isActive():
                self.look_timer.stop()
            if self.look_timer2 and self.look_timer2.isActive():
                self.look_timer2.stop()
            return
        if self.look_timer and self.look_timer.isActive():
            self.look_timer.stop()
        self.look_timer = QTimer()
        self.look_timer.timeout.connect(lambda: self.GRP.switch_to_gif_by_index(4))
        self.look_timer.setSingleShot(False)
        self.look_timer.start(10000)
        if self.look_timer2 and self.look_timer2.isActive():
            self.look_timer2.stop()
        self.look_timer2 = QTimer()
        self.look_timer2.timeout.connect(lambda: self.GRP.switch_to_gif_by_index(5))
        self.look_timer2.setSingleShot(False)
        QTimer.singleShot(5000, lambda: self.start_second_animation())
    def start_second_animation(self):
        if not self.is_dragging and self.look_timer2:
            self.look_timer2.start(10000)
    def show_context_menu(self, pos):
        """显示右键菜单"""
        menu = QMenu(self.main_window)

        act1 = QAction("默认状态", self.main_window)
        act1.triggered.connect(self.act1Function)
        menu.addAction(act1)

        act2 = QAction("走走", self.main_window)
        act2.triggered.connect(self.act2Function)
        move_munu = QMenu(self.main_window)
        move_act1 = QAction("小走", self.main_window)
        move_act1.triggered.connect(lambda: self.act2Function())
        move_munu.addAction(move_act1)
        move_act2 = QAction("一直走", self.main_window)
        move_act2.triggered.connect(lambda: self.always_walk())
        move_munu.addAction(move_act2)
        act2.setMenu(move_munu)
        menu.addAction(act2)

        act3 = QAction("捏捏", self.main_window)
        act3.triggered.connect(self.act3Function)
        menu.addAction(act3)

        act4 = QAction("打打", self.main_window)
        act4.triggered.connect(self.act4Function)
        menu.addAction(act4)

        act5 = QAction("调整",self.main_window)
        Size_menu = QMenu(self.main_window)
        Size_act1 = QAction("默认状态", self.main_window)
        Size_act1.triggered.connect(lambda: self.size_set(250,250))
        Size_menu.addAction(Size_act1)
        Size_act2 = QAction("我喜欢大", self.main_window)
        Size_act2.triggered.connect(lambda: self.size_set(550,550))
        Size_menu.addAction(Size_act2)
        act5.setMenu(Size_menu)
        menu.addAction(act5)

        exit_act = QAction("退出", self.main_window)
        exit_act.triggered.connect(self.exitFunction)
        menu.addAction(exit_act)

        menu.exec(self.main_window.mapToGlobal(pos))

    def act1Function(self):
        self.GRP.switch_to_gif_by_index(0)
        # 初始化拖动变量
        self.drag_position = None
        # 布尔变量
        self.is_change_size = False
        self.large_size = False
        self.is_dragging = False
        # 添加移动动画相关属性
        self.walk_timer = None
        self.move_timer = QTimer()
        self.move_timer.timeout.connect(self.update_target_position)
        self.move_animation = None
        self.target_x = None
        self.target_y = None
        self.is_walking = False
        self.move_timer = None
        self.look_timer = None
        self.look_timer2 = None
        self.look_single_shot_timer = None
        self.look()

    def act2Function(self):
        self.is_dragging = True
        if self.look_timer and self.look_timer.isActive():
            self.look_timer.stop()
        self.GRP.switch_to_gif_by_index(random.randint(1, 3))
        self.update_target_position()
    def act3Function(self):
        self.GRP.switch_to_gif_by_index(6)
    def act4Function(self):
        self.GRP.switch_to_gif_by_index(7)
    def size_set(self,width,height):
        self.is_change_size = not self.is_change_size
        self.GRP.scale_watcher(self.is_change_size)
        self.width, self.height = width,height
        self.GRP.set_scaled_size(self.width, self.height)
        self.GRP.setFixedSize(self.width, self.height)
        self.main_window.resize(self.width, self.height)
    def update_target_position(self):
        self.is_walking = False
        screen_geometry = self.main_window.screen().availableGeometry()
        screen_width = screen_geometry.width()
        screen_height = screen_geometry.height()
        window_width = self.main_window.width()
        window_height = self.main_window.height()
        max_x = screen_width - window_width
        max_y = screen_height - window_height
        self.target_x = random.randint(0, max_x)
        self.target_y = random.randint(0, max_y)
        self.move_animation = QPropertyAnimation(self.main_window, b"pos")
        self.move_animation.setDuration(6000)
        self.move_animation.setStartValue(self.main_window.pos())
        self.move_animation.setEndValue(QPoint(self.target_x, self.target_y))
        self.move_animation.setEasingCurve(QEasingCurve.InOutQuad)  # 平滑的缓动效果
        self.move_animation.start()
        self.reset_timer = QTimer()
        self.reset_timer.timeout.connect(lambda:self.GRP.switch_to_gif_by_index(0))
        self.reset_timer.setSingleShot(True)  # 设置为单次触发
        self.reset_timer.start(6000)  # 6秒后执行
    def always_walk(self):
        self.is_dragging = True
        if self.look_timer and self.look_timer.isActive():
            self.look_timer.stop()
        self.GRP.switch_to_gif_by_index(random.randint(1, 3))
        self.is_walking = True
        if self.walk_timer and self.walk_timer.isActive():
            self.walk_timer.stop()
        self.walk_timer = QTimer()
        self.walk_timer.timeout.connect(self.update_target_position)
        self.walk_timer.start(1500)
    def exitFunction(self):
        sys.exit()

    def mousePressEvent(self, event):
        self.is_dragging = True
        self.GRP.switch_to_gif_by_index(random.randint(1, 3))
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = event.globalPosition().toPoint() - self.main_window.pos()
            event.accept()
        else:
            event.ignore()
    def mouseMoveEvent(self, event):
        if self.drag_position is not None:
            self.main_window.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()
        else:
            event.ignore()

    def mouseReleaseEvent(self, event):
        self.is_dragging = False
        self.GRP.switch_to_gif_by_index(0)
        self.look()
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = None
            event.accept()
        else:
            event.accept()