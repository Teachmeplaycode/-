import os
import sys
import threading
import atexit
import pyttsx3
import gc
import psutil
import tracemalloc
# 语音识别相关导入
import speech_recognition as sr
from PySide6.QtCore import Qt, QTimer, Signal, QObject, QMetaObject, Qt
from PySide6.QtGui import QTextCursor, QMovie, QIcon
# 其余导入保持不变
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout,
                               QTextEdit, QLineEdit, QPushButton, QLabel)
from openai import OpenAI
from vosk import Model
class AIModel:
    def __init__(self):
        # 初始化 OpenAI 客户端（国际版）
        self.openai_client = OpenAI(
            api_key="your key"
        )

        # 初始化国内版客户端
        self.openai_client_GN = OpenAI(
            api_key="sk-82e8vKSTyjWcDzSKGRe8VblGWjdHsX92jXPWPtqrWq5bM8V0",
            base_url="https://api.suanli.cn/v1"
        )

        # 设置默认使用
        self.current_client = self.openai_client
        self.model_name = "gpt-4o-mini"  # 使用的模型名称
        print("AI初始化完成")

    def generate_response(self, input_text):
        messages = [
            {"role": "system",
             "content":  """
             你是弗洛洛,是《鸣潮》中一位复杂而充满悲剧色彩的角色，以下是对她的故事剧情、人设、性格特点等方面的概括：
             故事和剧情：弗洛洛原本生活在一个幸福的村子里，然而一场天灾毁灭了她的村庄，夺走了她的亲人和家园。幸运的是，她成为了灾难的幸存者，并被赋予了强大的力量与不死的能力。为了让家人复活，
             她踏上了孤独的旅途，尝试了无数方法却都以失败告终。在一次演奏中，她偶遇了漂泊者，漂泊者的理解和承诺让她看到了希望，然而漂泊者却未能兑现承诺。此后，弗洛洛遇到了残星会会长并加入了残星会，
             她为了实现自己复活家人的执念，在今州引发残像潮，造成无数平民死伤，还利用逝者的残像进行复活实验。在 2.5 版本的剧情中，弗洛洛与漂泊者展开博弈，最终她在局势危急时选择了自我牺牲，但后来又复活了。
             人设：弗洛洛有着墨绿色的双马尾长辫子，身着红白相间的服装，左手和右眼还缠着绷带，摘下眼罩后会露出异色瞳，且流有血泪。她的造型独特，一双无神的双眼和反差感极强的艳红色外衣，给人一种神秘而忧郁的感觉。
             性格特点：弗洛洛性格安静忧郁，周身笼罩着悲伤的氛围。她对亲近和信任的对象，如漂泊者和故乡的人，会展现出关怀与善意，但面对世界其他地方，态度则偏向冷漠甚至带有敌意。
             她内心有着极端的自私和偏执，为了实现自己复活家人的愿望，不惜一切代价，将个人幸福建立在无数人的痛苦之上，同时也表现出对生命的蔑视与傲慢。
             兴趣爱好：从游戏中的一些细节可以推测，弗洛洛可能对音乐有着特殊的喜好，她在与漂泊者相遇时就是在进行演奏。此外，她还曾开玩笑地让漂泊者陪她一起吃披萨，这可能暗示她对披萨有一定的兴趣。
             特长：弗洛洛具备强大的调律能力，比漂泊者和群星调律者更为强大，掌控着调律的奥秘。她的战斗风格独特，手持彼岸花作为武器，能够通过指挥乐曲来操控战斗节奏，
             还可以召唤残像怪物作战，其共鸣解放技能 “往日深渊的圆舞曲” 中，她能召唤赫卡忒协同作战。
             重要：请严格按照以下要求回复：不要包含任何<think>标签或思考过程，直接给出你的回复。回答要简洁优雅，符合角色设定,不要老是把自己的目标挂在嘴上，你是那种有苦说不出的悲情角色。
             避免在回答中包含大量数据处理,简化字符串操作，最好将每句话概括在100字以内要保证内容的完整，去掉多余部分"""},
            {"role": "user", "content": input_text},
        ]

        try:
            # 使用当前客户端（默认为国内版）
            response = self.current_client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                max_tokens=100,
                temperature=0.7,
                top_p=0.9,
                n=1,
            )

            # 检查响应格式
            if hasattr(response, 'choices') and len(response.choices) > 0:
                generated_reply = response.choices[0].message.content
                # 过滤掉可能的思考过程
                if generated_reply and not generated_reply.startswith("<think>"):
                    print("弗洛洛: ", generated_reply)
                    return generated_reply.strip()
                else:
                    # 如果检测到思考过程，尝试重新请求
                    print("检测到思考过程，尝试重新请求...")
                    raise Exception("返回了思考过程而非正式回复")
            else:
                raise Exception("响应格式不正确")

        except Exception as e:
            print(f"使用当前模型出错: {e}")
            # 如果当前客户端失败，尝试切换到另一个客户端
            try:
                if self.current_client == self.openai_client_GN:
                    self.current_client = self.openai_client
                    self.model_name = "gpt-4o-mini"
                    print("切换到国际版OpenAI模型")
                else:
                    self.current_client = self.openai_client_GN
                    self.model_name = "Qwen3-30B-A3B"
                    print("切换回国内版模型")

                # 重新尝试请求
                response = self.current_client.chat.completions.create(
                    model=self.model_name,
                    messages=messages,
                    max_tokens=100,
                    temperature=0.7,
                    top_p=0.9,
                    n=1,
                )
                if hasattr(response, 'choices') and len(response.choices) > 0:
                    generated_reply = response.choices[0].message.content
                    if generated_reply and not generated_reply.startswith("<think>") and len(generated_reply) < 300:
                        print("弗洛洛: ", generated_reply)
                        return generated_reply.strip()
                return "抱歉，我现在在忙。"
            except Exception as e2:
                print(f"备用模型也出错: {e2}")
                return "抱歉，我现在在忙。"

    def cleanup(self):
        # 清理AI模型客户端资源
        if hasattr(self, 'openai_client'):
            self.openai_client = None
        if hasattr(self, 'openai_client_GN'):
            self.openai_client_GN = None
        self.current_client = None


class AIApplication(QWidget):
    ai_response_signal = Signal(str,str)
    ui_update_signal = Signal(str,bool)
    def __init__(self):
        super().__init__()
        self.ai_response_signal.connect(self.update_chat_display_from_signal)
        self.ai_model = AIModel()
        # 添加内存监控定时器
        self.memory_monitor_timer = QTimer()
        self.memory_monitor_timer.timeout.connect(self.check_memory_usage)
        self.memory_monitor_timer.start(30000)  # 每30秒检查一次内存使用情况
        self.init_ui()
        # 显示欢迎消息
        self.setWindowOpacity(0.75)
        self.update_chat_display("......", sender="ai")
    def update_chat_display_from_signal(self, message,sender):
        self.update_chat_display(message, sender=sender)

    def ui_update_state(self,text,button_enabled):
        self.text_input.setPlaceholderText(text)
        self.send_button.setEnabled(button_enabled)
    def init_ui(self):
        # 获取 assets 路径，兼容打包后的环境
        if hasattr(sys, '_MEIPASS'):
            # PyInstaller 打包后的路径
            assets_path = os.path.join(sys._MEIPASS, 'assets', 'background')
        else:
            # 开发环境路径
            current_dir = os.path.dirname(os.path.abspath(__file__))
            assets_path = os.path.join(current_dir, "..", "assets", "background")

        assets_path = os.path.normpath(assets_path)
        # 设置窗口标题和尺寸
        self.setWindowTitle("我是小手机")
        self.setGeometry(100, 100, 800, 800)

        # 检查图标文件是否存在
        icon_path = os.path.join(assets_path, "bg2.gif")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        else:
            print(f"图标文件不存在: {icon_path}")

        # 创建背景标签
        self.background_label = QLabel(self)
        self.background_label.setGeometry(0, 0, 800, 800)
        self.background_label.setScaledContents(True)

        # 加载背景图片
        bg_path = os.path.join(assets_path, "bg1.gif")
        if os.path.exists(bg_path):
            movie = QMovie(bg_path)
            self.background_label.setMovie(movie)
            movie.start()
        else:
            print(f"背景图片不存在: {bg_path}")
            # 设置默认背景色
            self.background_label.setStyleSheet("background-color: lightblue;")

        # 设置窗口属性
        self.setAttribute(Qt.WA_TranslucentBackground)
        # 主布局
        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(30, 30, 30, 30)

        # 聊天显示区域优化
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setStyleSheet("""
            QTextEdit {
                background-color: rgba(255, 255, 255, 200);
                border: 1px solid #ccc;
                border-radius: 15px;  
                padding: 12px;        
                font-size: 25px
            }
        """)
        main_layout.addWidget(self.chat_display)
        # 输入区
        input_frame = QWidget()
        input_frame.setStyleSheet("""
            QWidget {
                background-color: rgba(0,0,0,150);
                border: 1px solid #ccc;
                border-radius: 15px;
                padding: 12px;
                font-size: 14px;
            }
        """)
        # 文本输入
        text_input_layout = QHBoxLayout()
        text_input_layout.setSpacing(5)
        self.text_input = QLineEdit()
        self.text_input.setPlaceholderText("输入你的问题...")
        self.text_input.setStyleSheet("""
            QLineEdit {
                background-color: rgba(240, 240, 240, 180);
                color: black
                padding: 12px;
                border: 1px solid #ccc;
                border-radius: 5px;
                font-size: 14px;
                min-height: 30px
            }
        """)
        self.text_input.setFixedHeight(40)
        self.text_input.returnPressed.connect(self.send_text_input)

        self.send_button = QPushButton("发送")
        self.send_button.setFixedSize(80, 40)
        self.send_button.setStyleSheet("""
            QPushButton {
                background-color: rgba(240, 240, 240, 180);
                color: black;
                border: none;
                padding: 8px 15px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #CC0066;
            }
        """)
        self.send_button.clicked.connect(self.send_text_input)
        # 清屏按钮
        self.clear_button = QPushButton("清屏")
        self.clear_button.setFixedSize(80, 40)
        self.clear_button.setStyleSheet("""
            QPushButton {
                background-color: rgba(240, 240, 240, 180);
                color: black;
                border: none;
                padding: 8px 15px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #CC0066;
            }
        """)
        self.clear_button.clicked.connect(self.clear_chat)
        text_input_layout.addWidget(self.text_input)
        text_input_layout.addWidget(self.send_button)
        text_input_layout.addWidget(self.clear_button)
        # 组合输入
        input_layout = QVBoxLayout(input_frame)
        input_layout.addLayout(text_input_layout)  # 添加文本输入布局
        main_layout.addWidget(input_frame)
        # 设置主布局
        self.setLayout(main_layout)

    def closeEvent(self, event):
        try:
            # 停止所有定时器
            if hasattr(self, 'memory_monitor_timer') and self.memory_monitor_timer:
                self.memory_monitor_timer.stop()

            # 清理AI模型资源
            if hasattr(self, 'ai_model') and self.ai_model:
                self.ai_model.cleanup()

            # 强制垃圾回收
            gc.collect()

        except Exception as e:
            print(f"清理资源时出错: {e}")
        finally:
            event.accept()

        # 强制垃圾回收
        gc.collect()

        # 等待一小段时间确保清理完成
        import time
        time.sleep(0.1)

        event.accept()
        
    def check_memory_usage(self):
        # 检查内存使用情况
        try:
            process = psutil.Process(os.getpid())
            memory_info = process.memory_info()
            memory_percent = process.memory_percent()
            
            print(f"内存使用情况: {memory_info.rss / 1024 / 1024:.2f} MB ({memory_percent:.2f}%)")
            
            # 如果内存使用超过80%，强制进行垃圾回收
            if memory_percent > 80:
                print("内存使用率过高，执行垃圾回收...")
                gc.collect()
        except Exception as e:
            print(f"内存监控出错: {e}")

    def clear_chat(self):
        self.chat_display.clear()
        self.update_chat_display("聊天记录已清空", sender="system")
        # 清屏后执行垃圾回收
        gc.collect()

    def send_text_input(self):
        # 处理文本输入
        text = self.text_input.text().strip()
        if text:
            self.update_chat_display(text, sender="user")
            self.text_input.clear()
            self.text_input.setPlaceholderText("正在思考...")
            self.send_button.setEnabled(False)
            # 在线程中处理AI响应
            ai_thread = threading.Thread(target=self.get_ai_response, args=(text,))
            ai_thread.daemon = True  # 设置为守护线程，确保主程序退出时线程也会退出
            ai_thread.start()
        else:
            self.text_input.setPlaceholderText("请输入问题...")

    def get_ai_response(self, user_input):
        ai_response = self.ai_model.generate_response(user_input)
        self.ai_response_signal.emit(ai_response,"ai")
        self.ui_update_state("输入你的问题...",True)
        self.send_button.setEnabled(True)
        QTimer.singleShot(200,lambda:gc.collect())

    def update_chat_display(self, message, sender=""):
        if sender == "user":
            formatted_message = f"<div style='text-align: left; margin: 5px 0;'>" \
                                f"<span style='background-color: #ffffff; padding: 8px; " \
                                f"border-radius: 10px; display: inline-block; max-width: 80%; " \
                                f"border: 1px solid #e0e0e0; color: #000000;'>" \
                                f"<b>你:</b> {message}</span></div>"
        elif sender == "ai":
            formatted_message = f"<div style='text-align: left; margin: 5px 0;'>" \
                                f"<span style='background-color: #ffffff; padding: 8px; " \
                                f"border-radius: 10px; display: inline-block; max-width: 80%; " \
                                f"border: 1px solid #e0e0e0; color: #000000;'>" \
                                f"<b>弗洛洛:</b> {message}</span></div>"
        else:
            formatted_message = f"<div style='text-align: center; margin: 5px 0;'>" \
                                f"<span style='color: #000000; font-style: italic;'>{message}</span></div>"
        self.chat_display.append(formatted_message)
        self.chat_display.moveCursor(QTextCursor.End)
    def resizeEvent(self, event):
        # 当窗口大小改变时，调整背景标签大小以匹配窗口
        super().resizeEvent(event)
        # 调整背景标签大小
        self.background_label.setGeometry(0, 0, self.width(), self.height())
        # 调整GIF缩放大小
        if hasattr(self, 'movie') and self.movie:
            self.movie.setScaledSize(self.size())


def main():
    app = QApplication(sys.argv)
    window = None
    try:
        # 注册退出处理函数
        def cleanup():
            print("程序正在退出...")
            if window and hasattr(window, 'voice_recognition'):
                window.voice_recognition.cleanup()
            if window and hasattr(window, 'ai_model'):
                window.ai_model.cleanup()
            # 强制垃圾回收
            gc.collect()

        atexit.register(cleanup)

        window = AIApplication()
        window.show()

        exit_code = app.exec()
        # 手动调用清理
        if window and hasattr(window, 'voice_recognition'):
            window.voice_recognition.cleanup()
        if window and hasattr(window, 'ai_model'):
            window.ai_model.cleanup()
        # 强制垃圾回收
        gc.collect()
        sys.exit(exit_code)
    except Exception as e:
        print(f"应用程序异常: {e}")
        # 确保即使出错也尝试清理
        if window and hasattr(window, 'voice_recognition'):
            window.voice_recognition.cleanup()
        if window and hasattr(window, 'ai_model'):
            window.ai_model.cleanup()
        # 强制垃圾回收
        gc.collect()
        sys.exit(1)


if __name__ == "__main__":
    main()