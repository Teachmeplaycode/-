# modules/resize.py

def execute(manager, width, height):
    """执行调整大小功能"""
    manager.is_change_size = not manager.is_change_size
    manager.GRP.scale_watcher(manager.is_change_size)
    manager.width, manager.height = width, height
    manager.GRP.set_scaled_size(manager.width, manager.height)
    manager.GRP.setFixedSize(manager.width, manager.height)
    manager.main_window.resize(manager.width, manager.height)

def default_size(manager):
    """设置默认大小"""
    execute(manager, 250, 250)

def large_size(manager):
    """设置大尺寸"""
    execute(manager, 550, 550)
