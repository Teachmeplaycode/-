# modules/default_state.py
import random
from PySide6.QtCore import QTimer

def execute(manager):
    """执行默认状态功能"""
    manager.GRP.switch_to_gif_by_index(0)
    # 初始化拖动变量
    manager.drag_position = None
    # 布尔变量
    manager.is_change_size = False
    manager.large_size = False
    manager.is_dragging = False
    # 添加移动动画相关属性
    manager.walk_timer = None
    manager.move_timer = QTimer()
    manager.move_timer.timeout.connect(manager.update_target_position)
    manager.move_animation = None
    manager.target_x = None
    manager.target_y = None
    manager.is_walking = False
    manager.move_timer = None
    manager.look_timer = None
    manager.look_timer2 = None
    manager.look_single_shot_timer = None
    manager.look()
