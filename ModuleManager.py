# ModuleManager.py
import os
import sys
import importlib.util
from pathlib import Path


class ModuleManager:
    def __init__(self, modules_dir="modules"):
        # 兼容打包后的路径
        if hasattr(sys, '_MEIPASS'):
            # PyInstaller 打包后的路径
            self.modules_dir = Path(sys._MEIPASS) / 'Main' / 'modules'
        else:
            # 开发环境路径
            self.modules_dir = Path(__file__).parent

        print(f"模块目录设置为: {self.modules_dir}")
        print(f"模块目录是否存在: {self.modules_dir.exists()}")

        if self.modules_dir.exists():
            print("目录中的文件:")
            for item in self.modules_dir.iterdir():
                print(f"  - {item.name}")

        self.modules_dir.mkdir(exist_ok=True)
        self.loaded_modules = {}

    def load_module(self, module_name):
        """动态加载模块"""
        # 构建模块路径
        module_path = self.modules_dir / f"{module_name}.py"

        print(f"尝试加载模块: {module_name}")
        print(f"模块路径: {module_path}")
        print(f"文件是否存在: {module_path.exists()}")

        if module_path.exists():
            try:
                spec = importlib.util.spec_from_file_location(module_name, module_path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                self.loaded_modules[module_name] = module
                print(f"成功加载模块: {module_name}")
                return module
            except Exception as e:
                print(f"加载模块 {module_name} 失败: {e}")
                raise
        else:
            raise FileNotFoundError(f"模块 {module_name} 未找到于 {module_path}")

    def execute_module_function(self, module_name, function_name, *args, **kwargs):
        """执行模块中的函数"""
        try:
            if module_name not in self.loaded_modules:
                self.load_module(module_name)

            module = self.loaded_modules[module_name]
            if hasattr(module, function_name):
                func = getattr(module, function_name)
                return func(*args, **kwargs)
            else:
                raise AttributeError(f"函数 {function_name} 在模块 {module_name} 中未找到")
        except Exception as e:
            print(f"执行模块函数失败 {module_name}.{function_name}: {e}")
            raise


# 全局模块管理器实例
module_manager = ModuleManager()
