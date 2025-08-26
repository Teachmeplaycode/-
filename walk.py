# modules/walk.py
import random

from PySide6.QtCore import QTimer


def execute(manager):
    """执行走动功能"""
    manager.is_dragging = True
    if manager.look_timer and manager.look_timer.isActive():
        manager.look_timer.stop()
    manager.GRP.switch_to_gif_by_index(random.randint(1, 3))
    manager.update_target_position()

def always_walk(manager):
    """执行一直走动功能"""
    manager.is_dragging = True
    if manager.look_timer and manager.look_timer.isActive():
        manager.look_timer.stop()
    manager.GRP.switch_to_gif_by_index(random.randint(1, 3))
    manager.is_walking = True
    if manager.walk_timer and manager.walk_timer.isActive():
        manager.walk_timer.stop()
    manager.walk_timer = QTimer()
    manager.walk_timer.timeout.connect(manager.update_target_position)
    manager.walk_timer.start(1500)
