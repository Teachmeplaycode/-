# ReadDir.py
import winreg
import os
import sys
import glob
import threading
import time
from pathlib import Path
import keyboard  # 需要安装: pip install keyboard
from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtCore import QUrl
try:
    import pythoncom
    import win32com.client

    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False
    print("警告: 未安装pywin32，无法解析快捷方式。请运行 'pip install pywin32' 安装")

# 语音识别相关导入
try:
    import speech_recognition as sr

    HAS_SPEECH_RECOGNITION = True
except ImportError:
    HAS_SPEECH_RECOGNITION = False
    print("警告: 未安装语音识别库。请运行 'pip install SpeechRecognition' 安装")

try:
    from vosk import Model

    HAS_VOSK = True
except ImportError:
    HAS_VOSK = False
    print("提示: 未安装Vosk库，将使用系统默认语音识别")
try:
    from PySide6.QtMultimedia import QSoundEffect
    from PySide6.QtCore import QUrl
    HAS_QSOUND = True
except ImportError:
    HAS_QSOUND = False
    print("提示: 未安装PySide6音频模块，将不播放音效")

class VoiceProgramLauncher:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.is_listening = False
        self.is_active = True  # 默认激活状态
        self.listener_thread = None
        self.vosk_model = None
        self.programs = []  # 存储所有程序信息
        self.last_command_time = 0  # 记录上次命令时间
        self.command_cooldown = 1  # 命令冷却时间（秒）- 缩短为1秒
        self.last_program = None  # 记录上次启动的程序
        self.sound_effect = None  # 音效播放器

        # 程序黑名单，防止启动某些程序
        self.program_blacklist = [
            "放大镜",
            "magnify",
            "magnifier",
            "Narrator",
            "屏幕阅读器"
        ]

        # 常见程序关键词映射（支持中英文）
        self.keyword_mappings = {
            "鸣潮": ["朝", "鸣", "明", "明朝", "鸣潮"],
            "微信": ["微信", "wechat", "weixin"],
            "QQ": ["qq", "扣扣", "tencent qq"],
            "网易云": ["网易云", "云音乐", "music", "netease", "cloud music"],
            "浏览器": ["浏览器", "edge", "chrome", "firefox", "browser"],
            "记事本": ["记事本", "notepad", "notebook"],
            "计算器": ["计算器", "calc", "calculator"],
            "画图": ["画图", "paint", "mspaint"],
            "cmd": ["cmd", "命令行", "终端", "command", "terminal"],
            "腾讯会议": ["腾讯会议", "会议", "tencent meeting", "meeting"],
            "钉钉": ["钉钉", "dingtalk", "ding ding"],
            "抖音": ["抖音", "tiktok", "douyin"],
            "哔哩哔哩": ["哔哩哔哩", "b站", "bilibili", "bili"],
            "Steam": ["steam", "steam client"],
            "Visual Studio": ["visual studio", "vs"],
            "PyCharm": ["pycharm", "python charm"],
            "IntelliJ IDEA": ["intellij", "idea"],
            "Photoshop": ["photoshop", "ps"],
            "Premiere": ["premiere", "pr"],
            "After Effects": ["after effects", "ae"],
            "Excel": ["excel", "microsoft excel"],
            "Word": ["word", "microsoft word"],
            "PowerPoint": ["powerpoint", "ppt", "microsoft powerpoint"],
            "WPS office": ["WPS", "WP", "WS", "wps"]
        }

        # 初始化
        self._initialize_recognizer()
        self._load_programs()
        self._initialize_sound_effect()  # 初始化音效

        # 启动键盘监听
        self._start_keyboard_listener()

    def _initialize_sound_effect(self):
        """初始化音效播放器"""
        if not HAS_QSOUND:
            print("[音效] 音效功能不可用")
            return

        try:
            self.sound_effect = QSoundEffect()

            # 直接构建音效文件路径 - 从项目根目录开始查找
            possible_paths = [
                os.path.join(
                    os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))),
                    'assets', 'sound', 'OK.mp3'),  # DeskPet/assets/sound/OK.mp3
                os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets',
                             'sound', 'OK.mp3'),  # Main/assets/sound/OK.mp3
                os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'sound', 'OK.mp3'),
                # modules/assets/sound/OK.mp3
            ]

            # PyInstaller 打包后的路径
            if hasattr(sys, '_MEIPASS'):
                possible_paths.insert(0, os.path.join(sys._MEIPASS, 'assets', 'sound', 'OK.mp3'))

            sound_path = None
            for path in possible_paths:
                path = os.path.normpath(path)
                if os.path.exists(path):
                    sound_path = path
                    break

            if sound_path:
                self.sound_effect.setSource(QUrl.fromLocalFile(sound_path))
                self.sound_effect.setVolume(100)
                print(f"[音效] 音效文件已加载: {sound_path}")
                self.sound_effect.play()
            else:
                print("[音效] 音效文件未找到")
                self.sound_effect = None

        except Exception as e:
            print(f"[音效] 音效初始化失败: {e}")
            self.sound_effect = None

    def _play_sound_effect(self):
        """播放音效"""
        if self.sound_effect:
            try:
                self.sound_effect.play()
            except Exception as e:
                print(f"[音效] 播放失败: {e}")

    def _initialize_recognizer(self):
        """初始化语音识别器"""
        try:
            # 校准环境噪音
            print("正在校准环境噪音...")
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            print("环境噪音校准完成")

            # 尝试加载Vosk模型
            if HAS_VOSK:
                try:
                    # 加载中文模型
                    model_path_cn = os.path.join(os.path.dirname(__file__), "model")
                    model_path_en = os.path.join(os.path.dirname(__file__), "model-en")

                    if os.path.exists(model_path_cn):
                        print("正在加载Vosk中文模型...")
                        self.vosk_model_cn = Model(model_path=model_path_cn)
                        print("Vosk中文模型加载成功")

                    if os.path.exists(model_path_en):
                        print("正在加载Vosk英文模型...")
                        self.vosk_model_en = Model(model_path=model_path_en)
                        print("Vosk英文模型加载成功")

                except Exception as e:
                    print(f"Vosk模型加载失败: {e}")
        except Exception as e:
            print(f"初始化语音识别器失败: {e}")

    def _load_programs(self):
        """加载所有程序信息"""
        print("正在扫描已安装的程序...")
        self.programs = get_shortcut_programs()
        print(f"共找到 {len(self.programs)} 个程序")

        # 显示所有程序（或者前20个）
        print("\n可用程序列表:")
        print("-" * 50)
        display_count = min(20, len(self.programs))  # 显示前20个程序
        for i, program in enumerate(self.programs[:display_count]):
            print(f"{i + 1}. {program['name']}")

        if len(self.programs) > 20:
            print(f"... 还有 {len(self.programs) - 20} 个程序")

    def _start_keyboard_listener(self):
        """启动键盘监听"""

        def on_key_event(event):
            if event.name == 'f' and event.event_type == 'down':
                self.is_active = not self.is_active
                status = "激活" if self.is_active else "暂停"
                print(f"\n[系统] 语音识别模式已{status} (按F键切换)")
                if self.is_active and not self.is_listening:
                    self.start_listening()

        # 在单独线程中监听键盘事件
        keyboard_thread = threading.Thread(target=lambda: keyboard.hook(on_key_event), daemon=True)
        keyboard_thread.start()

    def start_listening(self):
        """开始监听语音命令"""
        if not HAS_SPEECH_RECOGNITION:
            print("语音识别功能不可用")
            return

        if self.is_listening:
            return

        self.is_listening = True
        self.listener_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.listener_thread.start()
        print("\n[系统] 开始语音识别... 说出程序名称来启动程序")
        print("[提示] 支持中英文识别")
        print("[提示] 例如: '打开微信'、'启动QQ'、'run notepad'、'open chrome' 等")
        print("[提示] 说 '这样' 或 '同样' 可以重复上次操作")
        print("[提示] 按F键暂停语音识别")

    def stop_listening(self):
        """停止监听"""
        self.is_listening = False
        if self.listener_thread:
            self.listener_thread.join(timeout=2)
        print("\n[系统] 语音识别已暂停")

    def _listen_loop(self):
        """监听循环"""
        while self.is_listening:
            try:
                if self.is_active:
                    # print("[监听] 等待语音输入...")  # 调试信息
                    with self.microphone as source:
                        # 监听音频，设置较短的超时时间
                        audio = self.recognizer.listen(source, timeout=0.5, phrase_time_limit=5)

                    # 识别语音
                    text = self._recognize_speech(audio)
                    if text:
                        print(f"\n[识别] 你说: {text}")
                        self._process_command(text)
                else:
                    time.sleep(0.15)  # 暂停时短暂休眠

            except sr.WaitTimeoutError:
                # 超时继续监听
                continue
            except Exception as e:
                if self.is_listening:  # 只在仍在监听时打印错误
                    print(f"\n[错误] 语音识别出错: {e}")
                continue

    def _recognize_speech(self, audio):
        """识别语音（支持中英文）"""
        try:
            # 优先使用Google语音识别
            try:
                # 尝试多种语言识别
                languages = ["zh-CN", "en-US", "en-GB"]
                for lang in languages:
                    try:
                        result = self.recognizer.recognize_google(audio, language=lang)
                        if result:
                            print(f"[Google识别] 使用语言: {lang}")
                            return result
                    except:
                        continue
            except:
                pass

            # 如果Google识别失败，尝试使用Vosk
            if HAS_VOSK:
                try:
                    import vosk
                    import json

                    # 确定使用哪个模型
                    model_to_use = None
                    if hasattr(self, 'vosk_model_cn'):
                        model_to_use = self.vosk_model_cn
                    elif hasattr(self, 'vosk_model_en'):
                        model_to_use = self.vosk_model_en

                    if model_to_use:
                        recognizer = vosk.KaldiRecognizer(model_to_use, 16000)
                        audio_data = audio.get_raw_data(convert_rate=16000, convert_width=2)
                        recognizer.AcceptWaveform(audio_data)
                        result = recognizer.FinalResult()
                        result_dict = json.loads(result)
                        text = result_dict.get("text", "")
                        if text:
                            print("[Vosk识别] 识别成功")
                            return text
                except Exception as e:
                    print(f"[警告] Vosk识别失败: {e}")

            # 使用离线识别作为备选
            try:
                # 尝试中文离线识别
                result = self.recognizer.recognize_sphinx(audio, language="zh-CN")
                if result:
                    print("[Sphinx识别] 中文识别成功")
                    return result
            except:
                try:
                    # 尝试英文离线识别
                    result = self.recognizer.recognize_sphinx(audio, language="en-US")
                    if result:
                        print("[Sphinx识别] 英文识别成功")
                        return result
                except:
                    pass

            return None

        except Exception as e:
            print(f"[错误] 语音识别失败: {e}")
            return None

    def _process_command(self, text):
        """处理语音命令"""
        if not text:
            return

        current_time = time.time()
        # 添加冷却时间防止重复触发
        if current_time - self.last_command_time < self.command_cooldown:
            print("[提示] 命令冷却中，请稍后再试...")
            return

        text = text.lower().strip()
        print(f"[处理] 分析命令: {text}")

        # 检查是否是退出命令
        quit_keywords = ["退出", "quit", "exit", "关闭语音", "结束语音"]
        if any(keyword in text for keyword in quit_keywords):
            print("[系统] 正在退出语音识别...")
            self.stop_listening()
            return

        # 检查是否是重复命令
        repeat_keywords = ["这样", "同样", "重复", "再来一次", "再打开", "再启动", "again", "repeat", "same"]
        if any(keyword in text for keyword in repeat_keywords):
            if self.last_program:
                print(f"[重复] 重复上次操作: {self.last_program['name']}")
                self._play_sound_effect()  # 播放音效
                self._launch_program(self.last_program)
                self.last_command_time = current_time
                return
            else:
                print("[提示] 没有上次操作可以重复")
                return

        # 检查是否是激活/暂停命令
        activation_keywords = ["激活", "开始", "启动", "开启", "activate", "start", "resume"]
        deactivation_keywords = ["暂停", "停止", "关闭", "结束", "pause", "stop", "close"]

        for keyword in activation_keywords:
            if keyword in text:
                if not self.is_active:
                    self.is_active = True
                    print("[系统] 语音识别已激活")
                    return

        for keyword in deactivation_keywords:
            if keyword in text:
                if self.is_active:
                    self.is_active = False
                    print("[系统] 语音识别已暂停")
                    return

        # 查找匹配的程序
        matched_program = self._find_matching_program(text)
        if matched_program:
            self._play_sound_effect()  # 播放音效
            self._launch_program(matched_program)
            self.last_program = matched_program  # 保存上次启动的程序
            self.last_command_time = current_time
        else:
            # 检查是否包含否定词
            negative_words = ["不", "别", "不要", "取消", "no", "don't", "cancel"]
            if not any(word in text for word in negative_words):
                print(f"[提示] 未找到匹配的程序: {text}")
                print("[建议] 请说出完整的程序名称，或说'暂停'来暂停语音识别")

    def _is_program_blacklisted(self, program):
        """检查程序是否在黑名单中"""
        program_name = program["name"].lower()
        for blacklisted_name in self.program_blacklist:
            if blacklisted_name.lower() in program_name or program_name in blacklisted_name.lower():
                return True
        return False

    def _find_matching_program(self, text):
        """查找匹配的程序（支持中英文）"""
        if not text:
            return None

        # 移除常见的命令词
        command_words = ["打开", "启动", "运行", "开启", "请", "帮我", "open", "run", "start", "launch", "please"]
        clean_text = text.lower()
        for word in command_words:
            clean_text = clean_text.replace(word, "")

        clean_text = clean_text.strip()
        if not clean_text:
            return None

        print(f"[搜索] 搜索关键词: {clean_text}")

        # 特殊处理：如果用户说"浏览器"，优先匹配Edge浏览器
        if "浏览器" in clean_text or "browser" in clean_text:
            for program in self.programs:
                # 检查是否在黑名单中
                if self._is_program_blacklisted(program):
                    continue

                # 优先查找Microsoft Edge
                if "edge" in program["name"].lower() or "浏览器" in program["name"]:
                    print(f"[匹配] 通过浏览器关键词匹配: {program['name']}")
                    return program

                # 如果没有找到Edge，再查找其他浏览器
                if any(browser in program["name"].lower() for browser in ["chrome", "firefox", "browser"]):
                    print(f"[匹配] 通过浏览器关键词匹配: {program['name']}")
                    return program

        # 1. 首先检查关键词映射
        for program_name, keywords in self.keyword_mappings.items():
            for keyword in keywords:
                if keyword.lower() in clean_text or clean_text in keyword.lower():
                    # 在所有程序中查找这个程序名
                    for program in self.programs:
                        # 检查是否在黑名单中
                        if self._is_program_blacklisted(program):
                            continue

                        if program_name.lower() in program["name"].lower() or \
                                program_name in program["name"]:
                            print(f"[匹配] 通过关键词匹配: {program_name}")
                            return program

        # 2. 直接匹配程序名称
        best_match = None
        best_score = 0

        for program in self.programs:
            # 检查是否在黑名单中
            if self._is_program_blacklisted(program):
                continue

            program_name = program["name"].lower()

            # 完全匹配
            if clean_text == program_name or clean_text in program_name or program_name in clean_text:
                # 计算匹配度
                score = len(set(clean_text) & set(program_name)) / max(len(clean_text), len(program_name), 1)
                if score > best_score:
                    best_score = score
                    best_match = program

            # 部分匹配（更宽松）
            elif clean_text[:2] in program_name or clean_text[:3] in program_name:
                score = len(set(clean_text) & set(program_name)) / len(program_name)
                if score > best_score and score > 0.2:  # 至少20%匹配
                    best_score = score
                    best_match = program

            # 英文首字母匹配
            elif len(clean_text) >= 2:
                # 提取程序名的首字母
                program_initials = ''.join([word[0] for word in program_name.split() if word])
                if clean_text in program_initials or program_initials in clean_text:
                    score = 0.8  # 给较高分数
                    if score > best_score:
                        best_score = score
                        best_match = program

        if best_match:
            print(f"[匹配] 找到程序: {best_match['name']} (匹配度: {best_score:.2f})")

        return best_match

    def _launch_program(self, program):
        """启动程序"""
        # 双重检查，确保不会启动黑名单中的程序
        if self._is_program_blacklisted(program):
            print(f"[阻止] 禁止启动程序: {program['name']}")
            return

        try:
            executable_path = program["main_executable"]
            program_name = program["name"]

            print(f"[执行] 正在启动: {program_name}")

            # 检查文件是否存在
            if not os.path.exists(executable_path):
                print(f"[错误] 程序文件不存在: {executable_path}")
                return

            # 启动程序
            os.startfile(executable_path)

            print(f"[成功] 程序 '{program_name}' 已启动")

        except Exception as e:
            print(f"[错误] 启动程序失败: {e}")


def resolve_shortcut(shortcut_path):
    """
    解析Windows快捷方式(.lnk)的目标路径
    """
    if not HAS_WIN32:
        return shortcut_path

    try:
        pythoncom.CoInitialize()
        shell = win32com.client.Dispatch("WScript.Shell")
        shortcut = shell.CreateShortCut(shortcut_path)
        target_path = shortcut.Targetpath
        pythoncom.CoUninitialize()
        return target_path
    except Exception:
        return shortcut_path


def get_desktop_programs():
    """
    获取桌面快捷方式指向的程序
    """
    programs = []
    desktop_paths = [
        os.path.join(os.path.expanduser("~"), "Desktop"),
        os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop"),
    ]

    try:
        public_desktop = os.path.join(os.environ.get("PUBLIC", ""), "Desktop")
        if public_desktop and os.path.exists(public_desktop):
            desktop_paths.append(public_desktop)
    except:
        pass

    for desktop_path in desktop_paths:
        if os.path.exists(desktop_path):
            try:
                for item in os.listdir(desktop_path):
                    if item.endswith(".lnk"):
                        shortcut_path = os.path.join(desktop_path, item)
                        program_name = os.path.splitext(item)[0]
                        target_path = resolve_shortcut(shortcut_path)

                        if target_path and target_path.lower().endswith(".exe") and os.path.exists(target_path):
                            program_info = {
                                "name": program_name,
                                "shortcut_path": shortcut_path,
                                "main_executable": target_path,
                                "source": "desktop"
                            }

                            if not any(p["name"] == program_name and p["main_executable"] == target_path
                                       for p in programs):
                                programs.append(program_info)
            except Exception as e:
                pass

    return programs


def get_start_menu_programs():
    """
    获取开始菜单中的程序
    """
    programs = []
    start_menu_paths = [
        os.path.join(os.path.expanduser("~"), "AppData", "Roaming", "Microsoft", "Windows", "Start Menu", "Programs"),
        os.path.join(os.environ.get("PROGRAMDATA", ""), "Microsoft", "Windows", "Start Menu", "Programs"),
    ]

    for start_menu_path in start_menu_paths:
        if os.path.exists(start_menu_path):
            try:
                for root, dirs, files in os.walk(start_menu_path):
                    for file in files:
                        if file.endswith(".lnk"):
                            shortcut_path = os.path.join(root, file)
                            program_name = os.path.splitext(file)[0]
                            target_path = resolve_shortcut(shortcut_path)

                            if target_path and target_path.lower().endswith(".exe") and os.path.exists(target_path):
                                program_info = {
                                    "name": program_name,
                                    "shortcut_path": shortcut_path,
                                    "main_executable": target_path,
                                    "source": "start_menu"
                                }

                                if not any(p["name"] == program_name and p["main_executable"] == target_path
                                           for p in programs):
                                    programs.append(program_info)
            except Exception as e:
                pass

    return programs


def get_taskbar_programs():
    """
    获取任务栏中的程序（Windows 10/11）
    """
    programs = []
    taskbar_paths = [
        os.path.join(os.path.expanduser("~"), "AppData", "Roaming", "Microsoft", "Internet Explorer", "Quick Launch",
                     "User Pinned", "TaskBar"),
    ]

    for taskbar_path in taskbar_paths:
        if os.path.exists(taskbar_path):
            try:
                for item in os.listdir(taskbar_path):
                    if item.endswith(".lnk"):
                        shortcut_path = os.path.join(taskbar_path, item)
                        program_name = os.path.splitext(item)[0]
                        target_path = resolve_shortcut(shortcut_path)

                        if target_path and target_path.lower().endswith(".exe") and os.path.exists(target_path):
                            program_info = {
                                "name": program_name,
                                "shortcut_path": shortcut_path,
                                "main_executable": target_path,
                                "source": "taskbar"
                            }

                            if not any(p["name"] == program_name and p["main_executable"] == target_path
                                       for p in programs):
                                programs.append(program_info)
            except Exception:
                pass

    return programs


def get_running_taskbar_programs():
    """
    获取当前正在运行的任务栏程序（通过任务管理器方式）
    """
    programs = []
    try:
        import subprocess
        result = subprocess.run([
            'wmic', 'process', 'where', 'executablepath is not null',
            'get', 'name,executablepath', '/format:csv'
        ], capture_output=True, text=True)

        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')[1:]
            for line in lines:
                if line.strip():
                    parts = line.split(',', 2)
                    if len(parts) >= 3:
                        _, process_name, executable_path = parts
                        if executable_path and os.path.exists(executable_path):
                            program_name = os.path.splitext(process_name)[0]
                            program_info = {
                                "name": program_name,
                                "main_executable": executable_path,
                                "source": "running_processes"
                            }

                            if not any(p["name"] == program_name and p["main_executable"] == executable_path
                                       for p in programs):
                                programs.append(program_info)
    except Exception:
        pass

    return programs


def get_shortcut_programs():
    """
    获取所有快捷方式指向的程序
    """
    desktop_programs = get_desktop_programs()
    start_menu_programs = get_start_menu_programs()
    taskbar_programs = get_taskbar_programs()
    running_programs = get_running_taskbar_programs()

    all_programs = []
    program_keys = set()

    for program_list in [desktop_programs, start_menu_programs, taskbar_programs, running_programs]:
        for program in program_list:
            key = (program["name"], program["main_executable"])
            if key not in program_keys:
                program_keys.add(key)
                all_programs.append(program)

    return all_programs


def main(*args, **kwargs):
    print("=" * 50)
    print("语音程序启动器 (支持中英文)")
    print("=" * 50)
    print("正在扫描桌面和任务栏程序...")
    print("[提示] 按F键可以暂停/恢复语音识别")
    print("[提示] 说 '退出' 或 'quit' 可以退出语音识别模式")

    # 创建语音程序启动器
    launcher = VoiceProgramLauncher()

    try:
        # 开始监听
        launcher.start_listening()

        # 保持程序运行
        print("\n" + "=" * 50)
        print("语音识别已就绪！")
        print("请说出命令来启动程序，例如:")
        print("中文命令:")
        print("  • '打开微信'")
        print("  • '启动QQ'")
        print("  • '运行网易云音乐'")
        print("英文命令:")
        print("  • 'run notepad'")
        print("  • 'open chrome'")
        print("  • 'start steam'")
        print("重复命令:")
        print("  • '这样' 或 'again' - 重复上次操作")
        print("控制命令:")
        print("  • '说暂停' 或 'say pause' - 暂停语音识别")
        print("  • '说激活' 或 'say activate' - 激活语音识别")
        print("退出命令:")
        print("  • '退出' 或 'quit' - 退出语音识别")
        print("=" * 50)

        # 保持程序运行直到用户说出退出命令
        while launcher.is_listening:
            time.sleep(0.1)  # 减少CPU占用

    except KeyboardInterrupt:
        print("\n\n[系统] 收到停止信号...")
    except Exception as e:
        print(f"\n[错误] 程序运行出错: {e}")
    finally:
        # 停止监听
        launcher.stop_listening()
        print("[系统] 语音识别已退出")


if __name__ == "__main__":
    main()