# Manager.py
import random
import sys
from PySide6 import *
from PySide6.QtCore import QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMenu
from Main import Geographic
from Main.modules import open
from Main.modules import module_manager  # 在文件顶部导入
from my_imports import *

class Create:
    def __init__(self):
        # 创建主窗口
        self.ReadDir = None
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
        self.is_chat = False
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
        # 视频播放
        self.video_window = None
        self.media_player = None
        self.audio_output = None
        self.video_widget = None

        # 显示窗口
        self.ai_window = None
        self.main_window.show()

    def look(self):
        # 如果正在拖拽或处于聊天模式，则不执行 look 动画
        if self.is_dragging or self.is_chat:
            if self.look_timer and self.look_timer.isActive():
                self.look_timer.stop()
            if self.look_timer2 and self.look_timer2.isActive():
                self.look_timer2.stop()
            return

        # 原有的 look 逻辑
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
        # 只有在非拖拽且非聊天模式下才启动第二个动画
        if not self.is_dragging and not self.is_chat and self.look_timer2:
            self.look_timer2.start(10000)

    def show_context_menu(self, pos):
        """显示右键菜单"""
        menu = QMenu(self.main_window)

        act1 = QAction("默认状态", self.main_window)
        act1.triggered.connect(lambda: self.execute_module_function_safe("default_state", "execute", self))
        menu.addAction(act1)

        act2 = QAction("走走", self.main_window)
        move_munu = QMenu(self.main_window)
        move_act1 = QAction("小走", self.main_window)
        move_act1.triggered.connect(lambda: self.execute_module_function_safe("walk", "execute", self))
        move_munu.addAction(move_act1)
        move_act2 = QAction("一直走", self.main_window)
        move_act2.triggered.connect(lambda: self.execute_module_function_safe("walk", "always_walk", self))
        move_munu.addAction(move_act2)
        act2.setMenu(move_munu)
        menu.addAction(act2)

        act3 = QAction("捏捏", self.main_window)
        act3.triggered.connect(lambda: self.execute_module_function_safe("pinch", "execute", self))
        menu.addAction(act3)

        act4 = QAction("打打", self.main_window)
        act4.triggered.connect(lambda: self.execute_module_function_safe("hit", "execute", self))
        menu.addAction(act4)

        act5 = QAction("调整", self.main_window)
        Size_menu = QMenu(self.main_window)
        Size_act1 = QAction("默认状态", self.main_window)
        Size_act1.triggered.connect(lambda: self.execute_module_function_safe("resize", "default_size", self))
        Size_menu.addAction(Size_act1)
        Size_act2 = QAction("我喜欢大", self.main_window)
        Size_act2.triggered.connect(lambda: self.execute_module_function_safe("resize", "large_size", self))
        Size_menu.addAction(Size_act2)
        act5.setMenu(Size_menu)
        menu.addAction(act5)

        act6 = QAction("聊天(需要挂VPN)", self.main_window)
        act6.triggered.connect(lambda: self.execute_module_function_safe("chat", "execute", self))
        menu.addAction(act6)

        act7 = QAction("命令我来帮你打开软件", self.main_window)
        act7.triggered.connect(self.run_voice_recognition)
        menu.addAction(act7)

        exit_act = QAction("退出", self.main_window)
        exit_act.triggered.connect(self.exitFunction)
        menu.addAction(exit_act)

        menu.exec(self.main_window.mapToGlobal(pos))

    def execute_module_function_safe(self, module_name, function_name, *args, **kwargs):
        """安全执行模块函数"""
        try:
            # 使用已导入的 module_manager 实例
            module_manager.execute_module_function(module_name, function_name, *args, **kwargs)
        except Exception as e:
            print(f"执行模块 {module_name}.{function_name} 失败: {e}")

    def run_voice_recognition(self):
        """在后台线程运行语音识别，避免阻塞UI"""
        try:
            # 在新线程中运行语音识别
            import threading
            voice_thread = threading.Thread(target=self._voice_recognition_worker, daemon=True)
            voice_thread.start()
        except Exception as e:
            print(f"启动语音识别模块失败: {e}")

    def _voice_recognition_worker(self):
        """语音识别工作线程"""
        try:
            open.main()
        except Exception as e:
            print(f"语音识别运行出错: {e}")

    def on_ai_window_closed(self):
        """当AI窗口关闭时调用"""
        self.is_chat = False
        self.ai_window = None
        # 恢复 look 动画
        self.look()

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
        self.reset_timer.timeout.connect(lambda: self.GRP.switch_to_gif_by_index(0))
        self.reset_timer.setSingleShot(True)  # 设置为单次触发
        self.reset_timer.start(6000)  # 6秒后执行

    def exitFunction(self):
        from PySide6.QtWidgets import QApplication
        QApplication.quit()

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
