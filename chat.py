# modules/chat.py
from Main import AI


def execute(manager):
    """执行聊天功能"""
    manager.is_chat = True
    # 停止 look 动画
    if manager.look_timer and manager.look_timer.isActive():
        manager.look_timer.stop()
    if manager.look_timer2 and manager.look_timer2.isActive():
        manager.look_timer2.stop()

    manager.GRP.switch_to_gif_by_index(8)
    # 直接在当前进程中创建AI窗口而不是启动新进程
    try:
        if manager.ai_window is None:
            manager.ai_window = AI.AIApplication()
            manager.ai_window.destroyed.connect(manager.on_ai_window_closed)
        manager.ai_window.show()
        manager.ai_window.raise_()  # 确保窗口置顶
        manager.ai_window.activateWindow()  # 激活窗口
    except Exception as e:
        print(f"启动AI模块失败: {e}")
        manager.is_chat = False
