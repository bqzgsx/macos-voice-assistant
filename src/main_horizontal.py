#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能语音助手 - 16:9横屏优化版本
基于原始main.py，采用水平布局设计
左侧：示波器和控制面板
右侧：文本输入输出区域（最大化）
"""

import sys
import os
import asyncio
import subprocess
import signal
import time
import shutil
import threading
from datetime import datetime

try:
    import numpy as np
except ImportError:
    print("警告: numpy未安装")
    # 创建numpy替代品
    class NumpyMock:
        @staticmethod
        def linspace(start, stop, num): return [start + (stop-start)*i/(num-1) for i in range(num)]
        @staticmethod
        def sin(x): 
            import math
            if isinstance(x, list): return [math.sin(i) for i in x]
            return math.sin(x)
        @staticmethod
        def zeros(size): return [0] * size
        @staticmethod
        def frombuffer(data, dtype): return list(data)
        @staticmethod
        def exp(x):
            import math
            if isinstance(x, list): return [math.exp(i) for i in x]
            return math.exp(x)
        @property
        def pi(self): 
            import math
            return math.pi
        @property
        def int16(self): return int
        @property
        def float32(self): return float
        @property
        def random(self):
            class RandomMock:
                @staticmethod
                def random():
                    import random
                    return random.random()
            return RandomMock()
    np = NumpyMock()

try:
    from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout,
                                QTextEdit, QPushButton, QWidget, QLabel, QFrame, QSizePolicy,
                                QLineEdit, QListWidget, QListWidgetItem, QTabWidget, 
                                QFormLayout, QDialog, QFileDialog, QMessageBox, QComboBox,
                                QGroupBox, QCheckBox, QSpinBox)
    from PyQt6.QtCore import pyqtSignal, QObject, QThread, Qt, QTimer
    from PyQt6.QtGui import QFont, QPalette, QColor, QIcon, QPixmap, QPainter
except ImportError:
    print("警告: PyQt6未安装")
    # Create dummy classes to prevent errors
    class DummySignal:
        def connect(self, *args): pass
        def emit(self, *args): pass
    class DummyQt:
        class ItemDataRole:
            UserRole = 256
        class PenStyle:
            NoPen = 0
        class EchoMode:
            Password = 2
        class RenderHint:
            Antialiasing = 1
        def __getattr__(self, name): return 0
    
    class DummyWidget:
        def __init__(self, *args, **kwargs): pass
        def setFixedSize(self, w, h): pass
        def show(self): pass
        def hide(self): pass
        def update(self): pass
        def setText(self, text): pass
        def text(self): return ""
        def clear(self): pass
        def append(self, text): pass
        def toPlainText(self): return ""
        def addWidget(self, widget): pass
        def addLayout(self, layout): pass
        def addItem(self, item): pass
        def addTab(self, widget, title): pass
        def addRow(self, label, widget): pass
        def setCurrentIndex(self, index): pass
        def currentText(self): return ""
        def findText(self, text): return 0
        def setData(self, role, data): pass
        def data(self, role): return ""
        def currentItem(self): return self
        def setLayout(self, layout): pass
        def clicked(self): return DummySignal()
        def timeout(self): return DummySignal()
        def start(self, interval=None): pass
        def stop(self): pass
        def isActive(self): return False
        def exec(self): pass
        def accept(self): pass
        def reject(self): pass
        def moveToThread(self, thread): pass
        def quit(self): pass
        def wait(self): pass
        def isRunning(self): return False
        def started(self): return DummySignal()
        def setStyleSheet(self, style): pass
        def setObjectName(self, name): pass
        def style(self): return self
        def unpolish(self, widget): pass
        def polish(self, widget): pass
        def setEnabled(self, enabled): pass
        def setModal(self, modal): pass
        def resize(self, w, h): pass
        def setWindowTitle(self, title): pass
        def setEchoMode(self, mode): pass
        def setPlaceholderText(self, text): pass
        def strip(self): return ""
        def setRenderHint(self, hint): pass
        def setBrush(self, brush): pass
        def setPen(self, pen): pass
        def drawEllipse(self, x, y, w, h): pass
        def setAlphaF(self, alpha): pass
        @staticmethod
        def singleShot(delay, func): func()
        @staticmethod
        def information(parent, title, text): pass
        @staticmethod
        def warning(parent, title, text): pass
    
    QApplication = QMainWindow = QVBoxLayout = QHBoxLayout = DummyWidget
    QTextEdit = QPushButton = QWidget = QLabel = QFrame = QSizePolicy = DummyWidget
    QLineEdit = QListWidget = QListWidgetItem = QTabWidget = DummyWidget
    QFormLayout = QDialog = QFileDialog = QMessageBox = QComboBox = DummyWidget
    QGroupBox = QCheckBox = QSpinBox = QObject = QThread = QTimer = DummyWidget
    QFont = QPalette = QColor = QIcon = QPixmap = QPainter = DummyWidget
    pyqtSignal = lambda *args: DummySignal()
    Qt = DummyQt()
    
try:
    from dotenv import load_dotenv, set_key, unset_key
except ImportError:
    print("警告: python-dotenv未安装")
    def load_dotenv(): pass
    def set_key(*args): pass
    def unset_key(*args): pass

try:
    import pyaudio
except ImportError:
    print("警告: pyaudio未安装")
    class PyAudioMock:
        paInt16 = 8
        def __init__(self): pass
        def open(self, **kwargs): return self
        def read(self, frames): return b'\x00' * frames * 2
        def write(self, data): pass
        def close(self): pass
        def terminate(self): pass
        def get_device_count(self): return 0
        def get_device_info_by_index(self, index): return {"name": "Mock Device", "maxInputChannels": 1}
        def get_sample_size(self, format): return 2
        def stop_stream(self): pass
    pyaudio = PyAudioMock()
    
try:
    import wave
except ImportError:
    print("警告: wave模块未安装")
    class WaveMock:
        @staticmethod
        def open(filename, mode): return WaveMock()
        def setnchannels(self, channels): pass
        def setsampwidth(self, width): pass
        def setframerate(self, rate): pass
        def writeframes(self, data): pass
        def close(self): pass
    wave = WaveMock()

import tempfile
import asyncio
import edge_tts

try:
    import pyqtgraph as pg
except ImportError:
    print("警告: pyqtgraph未安装，声音可视化功能将不可用")
    class PyQtGraphMock:
        @staticmethod
        def setConfigOptions(**kwargs): pass
        @staticmethod
        def PlotWidget(): return PyQtGraphMock()
        def plot(self, *args, **kwargs): return PyQtGraphMock()
        def setData(self, *args, **kwargs): pass
        def setLabel(self, *args, **kwargs): pass
        def setRange(self, *args, **kwargs): pass
        def addItem(self, item): pass
    pg = PyQtGraphMock()

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# 加载环境变量
load_dotenv()

# 导入自定义模块
try:
    from src.wake_word_detector import WakeWordDetector
except ImportError:
    print("警告: wake_word_detector模块未找到")
    class WakeWordDetector:
        def __init__(self, *args): 
            self.wake_word_detected = pyqtSignal() if 'pyqtSignal' in globals() else DummySignal()
        def start(self): pass
        def stop(self): pass
        def isRunning(self): return False

try:
    from src.stt_handler import STTHandler
except ImportError:
    print("警告: stt_handler模块未找到")
    class STTHandler:
        def transcribe_audio(self, *args): return ""

try:
    from src.llm_handler import LLMHandler
except ImportError:
    print("警告: llm_handler模块未找到")
    class LLMHandler:
        def get_response(self, *args): return "模块未加载"

try:
    from src.tts_handler import TTSHandler
except ImportError:
    print("警告: tts_handler模块未找到")
    class TTSHandler:
        async def text_to_speech(self, *args): return None

try:
    from src.map_query_handler import MapQueryHandler
except ImportError:
    print("警告: map_query_handler模块未找到")
    class MapQueryHandler:
        def is_map_query(self, *args): return False
        def handle_query(self, *args): return None

try:
    from src.gui_layout_horizontal import HorizontalLayoutMixin
except ImportError:
    print("警告: gui_layout_horizontal模块未找到")
    class HorizontalLayoutMixin:
        def init_horizontal_ui(self): 
            # 创建基本的水平布局
            self.setWindowTitle("智能语音助手 - 16:9横屏优化版本")
            self.setGeometry(100, 100, 1200, 675)
            
            # 创建中央部件
            central_widget = QWidget()
            self.setCentralWidget(central_widget)
            
            # 创建主布局
            main_layout = QHBoxLayout(central_widget)
            
            # 左侧面板
            left_panel = QWidget()
            left_panel.setFixedWidth(400)
            left_layout = QVBoxLayout(left_panel)
            
            # 可视化面板
            self.visualization_widget = QWidget()
            self.visualization_widget.setFixedHeight(200)
            left_layout.addWidget(self.visualization_widget)
            
            # 控制面板
            control_panel = QWidget()
            control_layout = QVBoxLayout(control_panel)
            
            # 状态标签
            self.status_label = QLabel("状态: 待命")
            control_layout.addWidget(self.status_label)
            
            # 按钮
            self.toggle_button = QPushButton("开始监听")
            self.continuous_mode_button = QPushButton("持续对话: 关")
            self.settings_button = QPushButton("设置")
            
            control_layout.addWidget(self.toggle_button)
            control_layout.addWidget(self.continuous_mode_button)
            control_layout.addWidget(self.settings_button)
            
            # 音频列表
            self.audio_list = QListWidget()
            control_layout.addWidget(self.audio_list)
            
            control_panel.setLayout(control_layout)
            left_layout.addWidget(control_panel)
            left_panel.setLayout(left_layout)
            
            # 右侧面板
            right_panel = QWidget()
            right_layout = QVBoxLayout(right_panel)
            
            # 对话框
            self.conversation_box = QTextEdit()
            self.conversation_box.setReadOnly(True)
            right_layout.addWidget(self.conversation_box)
            
            # 文本输入
            input_layout = QHBoxLayout()
            self.text_input = QLineEdit()
            self.text_input.setPlaceholderText("输入文本消息...")
            send_button = QPushButton("发送")
            
            input_layout.addWidget(self.text_input)
            input_layout.addWidget(send_button)
            right_layout.addLayout(input_layout)
            
            right_panel.setLayout(right_layout)
            
            # 添加到主布局
            main_layout.addWidget(left_panel)
            main_layout.addWidget(right_panel)
            
            # 连接信号
            self.toggle_button.clicked.connect(self.toggle_wake_word_detection)
            self.continuous_mode_button.clicked.connect(self.toggle_continuous_mode)
            self.settings_button.clicked.connect(self.open_settings)
            send_button.clicked.connect(self.send_text_input)
            self.text_input.returnPressed = self.send_text_input
            self.audio_list.itemClicked.connect(self.play_selected_audio)
            
            # 初始化可视化曲线
            if pg:
                self.waveform_curve = pg.PlotWidget()
                self.spectrum_curve = pg.PlotWidget()
            else:
                self.waveform_curve = QWidget()
                self.spectrum_curve = QWidget()

# 音效管理器导入
try:
    from src.sound_effects import SoundEffectsManager
except ImportError:
    print("警告: sound_effects模块未找到")
    class SoundEffectsManager:
        def __init__(self): pass
        def play_startup(self): pass
        def play_wake_word_start(self): pass
        def play_wake_word_detected(self): pass
        def play_recording_start(self): pass
        def play_recording_stop(self): pass
        def play_processing(self): pass
        def play_response_ready(self): pass
        def play_error(self): pass
        def play_success(self): pass
        def is_enabled(self): return False

class BreathingCircle(QWidget):
    """呼吸圆圈动画组件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(30, 30)
        self.opacity = 0.3
        self.growing = True
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_animation)
        
    def start_animation(self):
        self.timer.start(50)
        self.show()
        
    def stop_animation(self):
        self.timer.stop()
        self.hide()
        
    def update_animation(self):
        if self.growing:
            self.opacity += 0.02
            if self.opacity >= 1.0:
                self.opacity = 1.0
                self.growing = False
        else:
            self.opacity -= 0.02
            if self.opacity <= 0.3:
                self.opacity = 0.3
                self.growing = True
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 设置颜色和透明度
        color = QColor(52, 152, 219)  # #3498db
        color.setAlphaF(self.opacity)
        painter.setBrush(color)
        painter.setPen(Qt.PenStyle.NoPen)
        
        # 绘制圆圈
        painter.drawEllipse(0, 0, 30, 30)

class SettingsDialog(QDialog):
    """设置对话框"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("设置")
        self.setModal(True)
        self.resize(500, 400)
        self.setup_ui()
        self.load_settings()
        
    def setup_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # 创建标签页
        self.tab_widget = QTabWidget()
        layout.addWidget(self.tab_widget)
        
        # TTS设置标签页
        self.create_tts_tab()
        
        # LLM设置标签页
        self.create_llm_tab()
        
        # 唤醒词设置标签页
        self.create_wake_word_tab()
        
        # 文件管理标签页
        self.create_file_management_tab()
        
        # 麦克风设置标签页
        self.create_microphone_tab()
        
        # 按钮
        button_layout = QHBoxLayout()
        self.save_button = QPushButton("保存")
        self.cancel_button = QPushButton("取消")
        
        self.save_button.clicked.connect(self.save_settings)
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        
        layout.addLayout(button_layout)
        
    def create_tts_tab(self):
        tts_widget = QWidget()
        layout = QFormLayout()
        
        # TTS语音选择 - 动态加载可用语音
        self.tts_voice_combo = QComboBox()
        self.load_available_voices()
        
        self.tts_rate_combo = QComboBox()
        self.tts_rate_combo.addItems(["+0%", "-50%", "-25%", "+25%", "+50%"])
        
        self.tts_volume_combo = QComboBox()
        self.tts_volume_combo.addItems(["+0%", "-50%", "-25%", "+25%", "+50%"])
        
        layout.addRow("语音:", self.tts_voice_combo)
        layout.addRow("语速:", self.tts_rate_combo)
        layout.addRow("音量:", self.tts_volume_combo)
        
        tts_widget.setLayout(layout)
        self.tab_widget.addTab(tts_widget, "TTS设置")
        
    def create_llm_tab(self):
        llm_widget = QWidget()
        layout = QFormLayout()
        
        # LLM模型选择 - 简化模型列表
        self.llm_model_combo = QComboBox()
        self.llm_model_combo.addItems([
            "moonshotai/kimi-k2:free",
            "openai/gpt-oss-20b:free",
            "openai/gpt-3.5-turbo"
        ])
        
        # API密钥输入
        self.llm_api_key_edit = QLineEdit()
        self.llm_api_key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        
        # 重新加载配置按钮
        self.reload_llm_config_button = QPushButton("重新加载LLM配置")
        self.reload_llm_config_button.clicked.connect(self.reload_llm_config)
        
        layout.addRow("模型:", self.llm_model_combo)
        layout.addRow("API密钥:", self.llm_api_key_edit)
        layout.addRow("", self.reload_llm_config_button)
        
        llm_widget.setLayout(layout)
        self.tab_widget.addTab(llm_widget, "LLM设置")
        
    def create_wake_word_tab(self):
        wake_word_widget = QWidget()
        layout = QFormLayout()
        
        self.wake_words_edit = QLineEdit()
        self.wake_words_edit.setPlaceholderText("用逗号分隔多个唤醒词")
        
        layout.addRow("唤醒词:", self.wake_words_edit)
        
        wake_word_widget.setLayout(layout)
        self.tab_widget.addTab(wake_word_widget, "唤醒词设置")
        
    def create_file_management_tab(self):
        file_widget = QWidget()
        layout = QVBoxLayout()
        
        # 音频文件管理
        audio_group = QGroupBox("音频文件管理")
        audio_layout = QVBoxLayout()
        
        self.delete_audio_button = QPushButton("删除所有音频文件")
        self.delete_audio_button.clicked.connect(self.delete_audio_files)
        audio_layout.addWidget(self.delete_audio_button)
        
        audio_group.setLayout(audio_layout)
        layout.addWidget(audio_group)
        
        # 笔记文件管理
        notes_group = QGroupBox("笔记文件管理")
        notes_layout = QVBoxLayout()
        
        self.delete_notes_button = QPushButton("删除所有笔记文件")
        self.delete_notes_button.clicked.connect(self.delete_notes_files)
        notes_layout.addWidget(self.delete_notes_button)
        
        notes_group.setLayout(notes_layout)
        layout.addWidget(notes_group)
        
        file_widget.setLayout(layout)
        self.tab_widget.addTab(file_widget, "文件管理")
        
    def create_microphone_tab(self):
        mic_widget = QWidget()
        layout = QVBoxLayout()
        
        self.test_mic_button = QPushButton("测试麦克风")
        self.test_mic_button.clicked.connect(self.test_microphone)
        layout.addWidget(self.test_mic_button)
        
        # 测试日志显示区域
        self.mic_test_log = QTextEdit()
        self.mic_test_log.setReadOnly(True)
        self.mic_test_log.setMaximumHeight(200)
        self.mic_test_log.setPlaceholderText("麦克风测试日志将在这里显示...")
        layout.addWidget(self.mic_test_log)
        
        mic_widget.setLayout(layout)
        self.tab_widget.addTab(mic_widget, "麦克风设置")
        
    def load_settings(self):
        """加载设置"""
        # 加载TTS设置
        tts_voice = os.getenv("TTS_VOICE", "zh-CN-XiaoxiaoNeural")
        index = self.tts_voice_combo.findText(tts_voice)
        if index >= 0:
            self.tts_voice_combo.setCurrentIndex(index)
        else:
            # 如果找不到，添加到列表中
            self.tts_voice_combo.addItem(tts_voice)
            self.tts_voice_combo.setCurrentText(tts_voice)
            
        tts_rate = os.getenv("TTS_RATE", "+0%")
        index = self.tts_rate_combo.findText(tts_rate)
        if index >= 0:
            self.tts_rate_combo.setCurrentIndex(index)
            
        tts_volume = os.getenv("TTS_VOLUME", "+0%")
        index = self.tts_volume_combo.findText(tts_volume)
        if index >= 0:
            self.tts_volume_combo.setCurrentIndex(index)
            
        # 加载LLM设置
        llm_model = os.getenv("LLM_MODEL", "moonshotai/kimi-k2:free")
        index = self.llm_model_combo.findText(llm_model)
        if index >= 0:
            self.llm_model_combo.setCurrentIndex(index)
        else:
            # 如果找不到，添加到列表中
            self.llm_model_combo.addItem(llm_model)
            self.llm_model_combo.setCurrentText(llm_model)
            
        self.llm_api_key_edit.setText(os.getenv("LLM_API_KEY", ""))
        
        # 加载唤醒词设置
        wake_words = os.getenv("WAKE_WORDS", "小助手,你好,助手")
        self.wake_words_edit.setText(wake_words)
        
    def save_settings(self):
        """保存设置"""
        env_file = os.path.join(os.path.dirname(__file__), '..', '.env')
        
        # 保存TTS设置
        set_key(env_file, "TTS_VOICE", self.tts_voice_combo.currentText())
        set_key(env_file, "TTS_RATE", self.tts_rate_combo.currentText())
        set_key(env_file, "TTS_VOLUME", self.tts_volume_combo.currentText())
        
        # 保存LLM设置
        set_key(env_file, "LLM_MODEL", self.llm_model_combo.currentText())
        if self.llm_api_key_edit.text().strip():
            set_key(env_file, "LLM_API_KEY", self.llm_api_key_edit.text().strip())
        
        # 保存唤醒词设置
        set_key(env_file, "WAKE_WORDS", self.wake_words_edit.text())
        
        QMessageBox.information(self, "成功", "设置已保存！")
        self.accept()
        
    def reload_llm_config(self):
        """重新加载LLM配置"""
        try:
            # 获取父窗口的LLM处理器并重新加载配置
            if hasattr(self.parent(), 'llm_handler'):
                success, message = self.parent().llm_handler.reload_config()
                if success:
                    # 重新加载UI中的设置
                    self.load_settings()
                    QMessageBox.information(self, "成功", message)
                else:
                    QMessageBox.warning(self, "错误", message)
            else:
                QMessageBox.warning(self, "错误", "无法找到LLM处理器")
        except Exception as e:
            QMessageBox.warning(self, "错误", f"重新加载LLM配置失败: {str(e)}")
        
    def delete_audio_files(self):
        """删除TTS音频文件"""
        audio_dir = os.path.join(os.path.dirname(__file__), '..', 'audio')
        if os.path.exists(audio_dir):
            try:
                deleted_count = 0
                for file in os.listdir(audio_dir):
                    # 只删除TTS生成的文件（tts_开头的文件）
                    if file.startswith("tts_") and (file.endswith(".mp3") or file.endswith(".wav")):
                        file_path = os.path.join(audio_dir, file)
                        os.remove(file_path)
                        deleted_count += 1
                QMessageBox.information(self, "成功", f"已删除 {deleted_count} 个TTS音频文件！")
            except Exception as e:
                QMessageBox.warning(self, "错误", f"删除TTS音频文件失败: {str(e)}")
        else:
            QMessageBox.information(self, "信息", "音频目录不存在")
            
    def delete_notes_files(self):
        """删除笔记文件"""
        notes_dir = os.path.join(os.path.dirname(__file__), '..', 'notes')
        if os.path.exists(notes_dir):
            try:
                shutil.rmtree(notes_dir)
                os.makedirs(notes_dir)
                QMessageBox.information(self, "成功", "笔记文件已删除！")
            except Exception as e:
                QMessageBox.warning(self, "错误", f"删除笔记文件失败: {str(e)}")
        else:
            QMessageBox.information(self, "信息", "笔记目录不存在")
            
    def test_microphone(self):
        """测试麦克风"""
        self.mic_test_log.clear()
        self.log_mic_test("开始麦克风测试...")
        
        try:
            # 初始化PyAudio
            self.log_mic_test("初始化音频系统...")
            audio = pyaudio.PyAudio()
            
            # 列出所有音频设备
            device_count = audio.get_device_count()
            self.log_mic_test(f"检测到 {device_count} 个音频设备")
            
            # 查找可用的输入设备
            input_devices = []
            for i in range(device_count):
                try:
                    device_info = audio.get_device_info_by_index(i)
                    if device_info['maxInputChannels'] > 0:
                        input_devices.append((i, device_info))
                        self.log_mic_test(f"  设备 {i}: {device_info['name']} (输入通道: {device_info['maxInputChannels']})")
                except Exception as e:
                    self.log_mic_test(f"  设备 {i}: 获取信息失败 - {str(e)}")
            
            if not input_devices:
                self.log_mic_test("❌ 未找到可用的输入设备")
                QMessageBox.warning(self, "错误", "未找到可用的输入设备")
                audio.terminate()
                return
            
            # 使用第一个可用的输入设备进行测试
            device_index, device_info = input_devices[0]
            self.log_mic_test(f"使用设备: {device_info['name']}")
            
            # 测试音频流
            self.log_mic_test("尝试打开音频流...")
            stream = audio.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=1024
            )
            
            self.log_mic_test("✅ 音频流打开成功")
            
            # 读取音频数据并分析
            self.log_mic_test("读取音频数据进行测试...")
            frames = []
            for i in range(10):  # 读取10帧数据
                data = stream.read(1024, exception_on_overflow=False)
                frames.append(data)
                
                # 计算音频电平
                import struct
                audio_data = struct.unpack('<' + 'h' * 1024, data)
                max_amplitude = max(abs(x) for x in audio_data)
                self.log_mic_test(f"  帧 {i+1}: 最大振幅 {max_amplitude}")
            
            stream.stop_stream()
            stream.close()
            self.log_mic_test("✅ 音频流关闭成功")
            
            # 检查是否有音频输入
            total_frames = len(frames)
            if total_frames > 0:
                self.log_mic_test(f"✅ 成功读取 {total_frames} 帧音频数据")
                self.log_mic_test("✅ 麦克风测试完成！设备工作正常")
                QMessageBox.information(self, "成功", "麦克风测试成功！设备工作正常")
            else:
                self.log_mic_test("❌ 未读取到音频数据")
                QMessageBox.warning(self, "警告", "麦克风可以打开但未检测到音频输入")
                
            audio.terminate()
            
        except Exception as e:
            error_msg = f"麦克风测试失败: {str(e)}"
            self.log_mic_test(f"❌ {error_msg}")
            QMessageBox.warning(self, "错误", error_msg)
    
    def log_mic_test(self, message):
        """记录麦克风测试日志"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        self.mic_test_log.append(log_message)
        # 自动滚动到底部
        cursor = self.mic_test_log.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        self.mic_test_log.setTextCursor(cursor)
    
    def load_available_voices(self):
        """加载可用的TTS语音"""
        # 使用默认语音列表，避免异步加载问题
        default_voices = [
            "zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural", "zh-CN-YunjianNeural",
            "zh-CN-XiaoyiNeural", "zh-CN-YunyangNeural", "zh-CN-YunxiaNeural",
            "zh-HK-HiuGaaiNeural", "zh-HK-HiuMaanNeural", "zh-HK-WanLungNeural",
            "zh-TW-HsiaoChenNeural", "zh-TW-YunJheNeural", "zh-TW-HsiaoYuNeural"
        ]
        self.tts_voice_combo.addItems(default_voices)
        
        # 在后台尝试获取最新语音列表
        try:
            import threading
            thread = threading.Thread(target=self.update_voices_async)
            thread.daemon = True
            thread.start()
        except Exception as e:
            print(f"启动语音更新线程失败: {e}")
    
    def update_voices_async(self):
        """在后台线程中更新语音列表"""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            voices = loop.run_until_complete(self.get_voices_async())
            loop.close()
            
            # 在主线程中更新UI
            if voices:
                voice_names = [voice['name'] for voice in voices]
                # 清空现有项目并添加新的
                self.tts_voice_combo.clear()
                self.tts_voice_combo.addItems(voice_names)
                print(f"成功更新语音列表，共{len(voice_names)}个语音")
        except Exception as e:
            print(f"后台更新语音列表失败: {e}")
    
    async def get_voices_async(self):
        """异步获取语音列表"""
        voices = await edge_tts.list_voices()
        
        # 过滤中文语音
        chinese_voices = []
        for voice in voices:
            if 'zh-CN' in voice['Locale'] or 'zh-TW' in voice['Locale'] or 'zh-HK' in voice['Locale']:
                chinese_voices.append({
                    'name': voice['ShortName'],
                    'display_name': voice['FriendlyName'],
                    'gender': voice['Gender'],
                    'locale': voice['Locale']
                })
        
        return chinese_voices

class Worker(QObject):
    """工作线程类"""
    transcription_ready = pyqtSignal(str)
    llm_response_ready = pyqtSignal(str)
    tts_finished = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, stt_handler=None, llm_handler=None, tts_handler=None, map_query_handler=None, sound_effects=None):
        super().__init__()
        # 使用传入的处理器，避免重复初始化
        self.stt_handler = stt_handler or STTHandler()
        self.llm_handler = llm_handler or LLMHandler()
        self.tts_handler = tts_handler or TTSHandler()
        self.map_query_handler = map_query_handler or MapQueryHandler()
        self.sound_effects = sound_effects
        self.is_recording = False
        self.audio_data = []
        self.sample_rate = 16000
        self.chunk_size = 1024
        self.audio = None
        self.stream = None
        
    def find_input_device(self, audio):
        """查找可用的输入设备"""
        input_device_index = None
        for i in range(audio.get_device_count()):
            try:
                device_info = audio.get_device_info_by_index(i)
                if device_info['maxInputChannels'] > 0:
                    # 尝试打开设备进行测试
                    test_stream = audio.open(
                        format=pyaudio.paInt16,
                        channels=1,
                        rate=self.sample_rate,
                        input=True,
                        input_device_index=i,
                        frames_per_buffer=self.chunk_size
                    )
                    test_stream.close()
                    input_device_index = i
                    break
            except Exception:
                continue
        return input_device_index
        
    def record_audio(self):
        """录制音频"""
        try:
            self.audio = pyaudio.PyAudio()
            input_device_index = self.find_input_device(self.audio)
            
            if input_device_index is None:
                self.error_occurred.emit("未找到可用的音频输入设备")
                return
                
            self.stream = self.audio.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=self.sample_rate,
                input=True,
                input_device_index=input_device_index,
                frames_per_buffer=self.chunk_size
            )
            
            self.audio_data = []
            self.is_recording = True
            
            print("开始录音...")
            
            # 录音10秒
            for _ in range(0, int(self.sample_rate / self.chunk_size * 10)):
                if not self.is_recording:
                    break
                data = self.stream.read(self.chunk_size)
                self.audio_data.append(data)
                
            print("录音结束")
            
            self.stream.stop_stream()
            self.stream.close()
            self.audio.terminate()
            
            if self.audio_data:
                # 直接处理音频，不保存用户输入的音频文件
                self.process_user_input()
                
        except Exception as e:
            self.error_occurred.emit(f"录音失败: {str(e)}")
            
    def stop_recording(self):
        """停止录音"""
        self.is_recording = False
        
    def process_user_input(self):
        """处理用户输入"""
        try:
            if not self.audio_data:
                self.error_occurred.emit("没有音频数据")
                return
                
            # 将音频数据转换为numpy数组
            if hasattr(np, 'frombuffer'):
                audio_np = np.frombuffer(b''.join(self.audio_data), dtype=np.int16)
                audio_float = [float(x) / 32768.0 for x in audio_np]
            else:
                # 简单的字节转换
                audio_data_bytes = b''.join(self.audio_data)
                audio_float = [0.0] * (len(audio_data_bytes) // 2)
            
            # 保存音频数据为临时文件
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            audio_dir = os.path.join(os.path.dirname(__file__), '..', 'audio')
            os.makedirs(audio_dir, exist_ok=True)
            temp_audio_file = os.path.join(audio_dir, f"temp_audio_{timestamp}.wav")
            
            # 将音频数据写入WAV文件
            wf = wave.open(temp_audio_file, 'wb')
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(self.sample_rate)
            wf.writeframes(b''.join(self.audio_data))
            wf.close()
            
            # 语音转文字
            print("开始语音识别...")
            transcription = self.stt_handler.transcribe_audio(temp_audio_file)
            
            # 删除临时文件
            try:
                os.remove(temp_audio_file)
            except:
                pass
            
            if not transcription or transcription.strip() == "":
                self.error_occurred.emit("语音识别失败或没有检测到语音")
                return
                
            print(f"识别结果: {transcription}")
            self.transcription_ready.emit(transcription)
            
            # 处理文本
            self.process_text_input(transcription)
            
        except Exception as e:
            self.error_occurred.emit(f"处理用户输入失败: {str(e)}")
            
    def process_text_input(self, text):
        """处理文本输入"""
        try:
            # 播放处理中音效
            if self.sound_effects and self.sound_effects.is_enabled():
                self.sound_effects.play_processing()
            
            # 检查是否是地图查询
            if self.map_query_handler.is_map_query(text):
                print("检测到地图查询")
                map_result = self.map_query_handler.handle_query(text)
                if map_result:
                    response = f"地图查询结果：\n{map_result}"
                else:
                    response = "抱歉，地图查询失败，请稍后重试。"
            else:
                # 使用LLM处理
                print("使用LLM处理查询...")
                response = self.llm_handler.get_response(text)
                
            if not response:
                response = "抱歉，我无法理解您的问题，请重新表述。"
                
            print(f"LLM响应: {response}")
            self.llm_response_ready.emit(response)
            
            # 文字转语音
            print("开始语音合成...")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            audio_dir = os.path.join(os.path.dirname(__file__), '..', 'audio')
            os.makedirs(audio_dir, exist_ok=True)
            tts_file = os.path.join(audio_dir, f"tts_{timestamp}.mp3")
            
            # 正确地调用异步方法
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                success = loop.run_until_complete(self.tts_handler.text_to_speech(response, tts_file))
                loop.close()
                
                if success:
                    print(f"TTS文件已保存: {success}")
                    self.tts_finished.emit(success)
                else:
                    self.error_occurred.emit("语音合成失败")
            except Exception as tts_error:
                print(f"TTS异步调用错误: {tts_error}")
                self.error_occurred.emit(f"语音合成失败: {str(tts_error)}")
                
        except Exception as e:
            self.error_occurred.emit(f"处理文本输入失败: {str(e)}")

class VoiceAssistantApp(QMainWindow, HorizontalLayoutMixin):
    """语音助手主应用程序 - 水平布局版本"""
    def __init__(self):
        super().__init__()
        self.continuous_mode = False
        self.is_listening = False
        self.is_playing_tts = False
        self.is_playing_audio = False  # 新增：跟踪历史音频播放状态
        self.current_audio_process = None
        
        # 初始化呼吸圆圈
        self.breathing_circle = BreathingCircle()
        
        # 初始化音效管理器
        self.sound_effects = SoundEffectsManager()
        print("音效系统初始化完成")
        
        # 初始化所有处理器（只初始化一次，避免重复加载模型）
        print("正在初始化语音处理器...")
        self.stt_handler = STTHandler()
        self.llm_handler = LLMHandler()
        self.tts_handler = TTSHandler()
        self.map_query_handler = MapQueryHandler()
        print("语音处理器初始化完成")
        
        # 播放启动音效
        if self.sound_effects.is_enabled():
            self.sound_effects.play_startup()
        
        # 使用水平布局初始化UI
        self.init_horizontal_ui()
        
        # 初始化工作线程
        self.init_worker()
        
        # 加载音频和文本历史
        self.load_audio_history()
        self.load_text_history()
        
        # 初始化可视化定时器
        if pg:
            self.visualization_timer = QTimer()
            self.visualization_timer.timeout.connect(self.update_visualization)
            
        # 初始化音频状态检查定时器
        self.audio_check_timer = QTimer()
        self.audio_check_timer.timeout.connect(self.check_audio_status)
        self.audio_check_timer.start(1000)  # 每秒检查一次音频状态
        
        # 初始化唤醒词检测器
        wake_words = os.getenv("WAKE_WORDS", "小助手,你好,助手").split(",")
        self.wake_word_detector = WakeWordDetector(wake_words)
        self.wake_word_detector.wake_word_detected.connect(self.on_wake_word_detected)
        
        # 自动启动唤醒词检测
        print("正在加载唤醒词检测模型...")
        QTimer.singleShot(1000, self.auto_start_wake_word_detection)  # 延迟1秒启动
        
    def auto_start_wake_word_detection(self):
        """自动启动唤醒词检测"""
        if not self.wake_word_detector.isRunning():
            self.wake_word_detector.start()
            self.toggle_button.setText("停止监听")
            self.toggle_button.setObjectName("stopButton")
            self.toggle_button.style().unpolish(self.toggle_button)
            self.toggle_button.style().polish(self.toggle_button)
            self.toggle_button.update()
            self.status_label.setText("状态: 监听中")
            print("唤醒词检测模型加载完毕")
            print("开始监听唤醒词...")
            
            # 播放开始监听音效
            if self.sound_effects.is_enabled():
                self.sound_effects.play_wake_word_start()
            
            # 开始声音可视化
            if pg:
                self.is_listening = True
                self.is_playing_tts = False
                self.visualization_timer.start(100)
        
    def toggle_continuous_mode(self):
        """切换持续对话模式"""
        self.continuous_mode = not self.continuous_mode
        if self.continuous_mode:
            self.continuous_mode_button.setText("持续对话: 开")
            self.continuous_mode_button.setStyleSheet("background-color: #4CAF50; color: white;")
            self.conversation_box.append("持续对话模式已开启。\n")
        else:
            self.continuous_mode_button.setText("持续对话: 关")
            self.continuous_mode_button.setStyleSheet("")
            self.conversation_box.append("持续对话模式已关闭。\n")
        
    def init_worker(self):
        """初始化工作线程"""
        self.worker = Worker(
            stt_handler=self.stt_handler,
            llm_handler=self.llm_handler,
            tts_handler=self.tts_handler,
            map_query_handler=self.map_query_handler,
            sound_effects=self.sound_effects
        )
        self.worker.transcription_ready.connect(self.on_transcription_ready)
        self.worker.llm_response_ready.connect(self.on_llm_response_ready)
        self.worker.tts_finished.connect(self.on_tts_finished)
        self.worker.error_occurred.connect(self.on_error)
        self.worker_thread = None  # 初始化线程变量
        
    def cleanup_worker_thread(self):
        """清理工作线程"""
        if hasattr(self, 'worker_thread') and self.worker_thread is not None:
            if self.worker_thread.isRunning():
                self.worker_thread.quit()
                self.worker_thread.wait(3000)  # 等待最多3秒
            self.worker_thread = None
        
    def load_audio_history(self):
        """加载历史音频文件（仅TTS生成的文件）"""
        self.audio_files = []
        self.audio_list.clear()
        
        # 查找项目目录中的audio文件夹
        audio_dir = os.path.join(os.path.dirname(__file__), '..', 'audio')
        if os.path.exists(audio_dir):
            for file in os.listdir(audio_dir):
                # 只加载TTS生成的文件（tts_开头的文件）
                if file.startswith("tts_") and (file.endswith(".mp3") or file.endswith(".wav")):
                    file_path = os.path.join(audio_dir, file)
                    self.audio_files.append(file_path)
                    # 添加到列表中
                    item = QListWidgetItem(file)
                    item.setData(Qt.ItemDataRole.UserRole, file_path)
                    self.audio_list.addItem(item)
    
    def load_text_history(self):
        """加载历史文本文件（对话记录）"""
        self.text_files = []
        self.text_list.clear()
        
        # 查找项目目录中的notes文件夹
        notes_dir = os.path.join(os.path.dirname(__file__), '..', 'notes')
        if os.path.exists(notes_dir):
            for file in os.listdir(notes_dir):
                # 只加载markdown文件
                if file.endswith(".md"):
                    file_path = os.path.join(notes_dir, file)
                    self.text_files.append(file_path)
                    # 添加到列表中
                    item = QListWidgetItem(file)
                    item.setData(Qt.ItemDataRole.UserRole, file_path)
                    self.text_list.addItem(item)
        
    def toggle_wake_word_detection(self):
        """切换唤醒词检测状态"""
        if not self.wake_word_detector.isRunning():
            self.wake_word_detector.start()
            self.toggle_button.setText("停止监听")
            self.toggle_button.setObjectName("stopButton")
            self.toggle_button.style().unpolish(self.toggle_button)
            self.toggle_button.style().polish(self.toggle_button)
            self.toggle_button.update()
            self.status_label.setText("状态: 监听中")
            self.conversation_box.append("开始监听唤醒词...\n")
            
            # 开始声音可视化
            if pg:
                self.is_listening = True
                self.is_playing_tts = False
                self.visualization_timer.start(100)
        else:
            self.wake_word_detector.stop()
            self.toggle_button.setText("开始监听")
            self.toggle_button.setObjectName("")
            self.toggle_button.style().unpolish(self.toggle_button)
            self.toggle_button.style().polish(self.toggle_button)
            self.toggle_button.update()
            self.status_label.setText("状态: 待命")
            self.conversation_box.append("停止监听唤醒词。\n")
            
            # 停止声音可视化
            if pg:
                self.is_listening = False
                if not self.is_playing_tts:
                    self.visualization_timer.stop()
                    # 检查可视化组件是否存在
                    if hasattr(self, 'waveform_curve') and hasattr(self, 'spectrum_curve'):
                        if hasattr(np, 'zeros'):
                            self.waveform_curve.setData(np.zeros(1000))
                            self.spectrum_curve.setData(np.zeros(500))
                        else:
                            self.waveform_curve.setData([0] * 1000)
                            self.spectrum_curve.setData([0] * 500)
    
    def on_wake_word_detected(self):
        """唤醒词检测到时的处理"""
        self.status_label.setText("状态: 唤醒")
        self.conversation_box.append("检测到唤醒词，开始录音...\n")
        self.breathing_circle.start_animation()
        
        # 播放检测到唤醒词音效
        if self.sound_effects.is_enabled():
            self.sound_effects.play_wake_word_detected()
        
        # 暂时停止唤醒词检测，避免重复触发
        if self.wake_word_detector.isRunning():
            self.wake_word_detector.stop()
        
        # 开始录音
        self.record_and_process()
        
    def record_and_process(self):
        """录音并处理"""
        self.status_label.setText("状态: 录音中")
        self.conversation_box.append("开始录音...\n")
        
        # 播放开始录音音效
        if self.sound_effects.is_enabled():
            self.sound_effects.play_recording_start()
        
        # 清理旧线程
        self.cleanup_worker_thread()
        
        # 为新线程创建新的Worker对象，传入已初始化的处理器
        self.worker_thread = QThread()
        self.worker = Worker(
            stt_handler=self.stt_handler,
            llm_handler=self.llm_handler,
            tts_handler=self.tts_handler,
            map_query_handler=self.map_query_handler
        )
        
        # 连接新Worker的信号
        self.worker.transcription_ready.connect(self.on_transcription_ready)
        self.worker.llm_response_ready.connect(self.on_llm_response_ready)
        self.worker.tts_finished.connect(self.on_tts_finished)
        self.worker.error_occurred.connect(self.on_error)
        
        # 将新Worker移动到新线程
        self.worker.moveToThread(self.worker_thread)
        self.worker_thread.started.connect(self.worker.record_audio)
        self.worker_thread.finished.connect(self.worker_thread.deleteLater)
        self.worker_thread.start()
        
    def send_text_input(self):
        """发送文本输入"""
        text = self.text_input.text().strip()
        if text:
            self.conversation_box.append(f"用户: {text}\n")
            self.text_input.clear()
            
            # 清理旧线程
            self.cleanup_worker_thread()
            
            # 为新线程创建新的Worker对象，传入已初始化的处理器
            self.worker_thread = QThread()
            self.worker = Worker(
                stt_handler=self.stt_handler,
                llm_handler=self.llm_handler,
                tts_handler=self.tts_handler,
                map_query_handler=self.map_query_handler
            )
            
            # 连接新Worker的信号
            self.worker.transcription_ready.connect(self.on_transcription_ready)
            self.worker.llm_response_ready.connect(self.on_llm_response_ready)
            self.worker.tts_finished.connect(self.on_tts_finished)
            self.worker.error_occurred.connect(self.on_error)
            
            # 将新Worker移动到新线程
            self.worker.moveToThread(self.worker_thread)
            self.worker_thread.started.connect(lambda: self.worker.process_text_input(text))
            self.worker_thread.finished.connect(self.worker_thread.deleteLater)
            self.worker_thread.start()
            
    def on_transcription_ready(self, transcription):
        """转录完成时的处理"""
        self.conversation_box.append(f"用户: {transcription}\n")
        self.status_label.setText("状态: 处理中")
        
    def on_llm_response_ready(self, response):
        """LLM响应准备就绪时的处理"""
        self.conversation_box.append(f"助手: {response}\n")
        self.status_label.setText("状态: 语音合成中")
        
        # 播放响应准备就绪音效
        if self.sound_effects.is_enabled():
            self.sound_effects.play_response_ready()
        
        # 保存对话到markdown
        self.save_conversation_to_markdown()
        
        # 重新加载文本历史
        self.load_text_history()
        
    def save_conversation_to_markdown(self):
        """保存对话到markdown文件"""
        try:
            notes_dir = os.path.join(os.path.dirname(__file__), '..', 'notes')
            os.makedirs(notes_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            markdown_file = os.path.join(notes_dir, f"conversation_{timestamp}.md")
            
            conversation_text = self.conversation_box.toPlainText()
            
            with open(markdown_file, 'w', encoding='utf-8') as f:
                f.write(f"# 对话记录 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write(conversation_text)
                
        except Exception as e:
            print(f"保存对话失败: {str(e)}")
        
    def on_tts_finished(self, audio_file):
        """TTS完成时的处理"""
        self.status_label.setText("状态: 播放中")
        self.conversation_box.append(f"语音文件已生成: {os.path.basename(audio_file)}\n")
        
        # 设置TTS播放状态并启动可视化
        if pg:
            self.is_listening = False
            self.is_playing_tts = True
            if not self.visualization_timer.isActive():
                self.visualization_timer.start(100)  # 每100ms更新一次
        
        # 播放音频
        self.play_audio_file(audio_file)
        
        # 重新加载音频历史
        self.load_audio_history()
        
        # 停止呼吸动画
        self.breathing_circle.stop_animation()
        
        # 在新线程中等待音频播放完成
        def wait_and_handle_completion():
            if hasattr(self, 'current_audio_process') and self.current_audio_process:
                self.current_audio_process.wait()  # 等待音频播放完毕
            
            # 停止TTS播放可视化
            if pg:
                self.is_playing_tts = False
                if not self.is_listening:
                    # 使用QTimer在主线程中停止可视化
                    QTimer.singleShot(0, self.stop_tts_visualization)
            
            # 如果是持续对话模式或者唤醒词检测按钮处于开启状态，重新开始监听
            if self.continuous_mode or (hasattr(self, 'toggle_button') and self.toggle_button.text() == "停止监听"):
                QTimer.singleShot(500, self.resume_wake_word_detection)
            else:
                QTimer.singleShot(0, lambda: self.status_label.setText("状态: 待命"))
        
        # 在新线程中等待音频播放完成，避免阻塞UI
        wait_thread = threading.Thread(target=wait_and_handle_completion)
        wait_thread.daemon = True
        wait_thread.start()
            
    def play_audio_file(self, audio_file):
        """播放音频文件"""
        try:
            # 停止当前播放的音频
            if hasattr(self, 'current_audio_process') and self.current_audio_process:
                self.current_audio_process.terminate()
            
            # 设置播放状态并启动可视化
            self.is_playing_audio = True
            if pg and hasattr(self, 'visualization_timer'):
                self.visualization_timer.start(50)  # 每50ms更新一次
            
            if sys.platform == "darwin":  # macOS
                self.current_audio_process = subprocess.Popen(["afplay", audio_file])
            elif sys.platform == "linux":  # Linux
                self.current_audio_process = subprocess.Popen(["aplay", audio_file])
            elif sys.platform == "win32":  # Windows
                import winsound
                winsound.PlaySound(audio_file, winsound.SND_FILENAME)
                
            print(f"开始播放音频: {audio_file}")
        except Exception as e:
            print(f"播放音频失败: {str(e)}")
            
    def play_selected_audio(self, item):
        """播放选中的音频文件"""
        audio_file = item.data(Qt.ItemDataRole.UserRole)
        if audio_file and os.path.exists(audio_file):
            self.play_audio_file(audio_file)
    
    def view_selected_text(self, item):
        """查看选中的文本文件"""
        text_file = item.data(Qt.ItemDataRole.UserRole)
        if text_file and os.path.exists(text_file):
            try:
                with open(text_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                # 在对话框中显示文本内容
                self.conversation_box.clear()
                self.conversation_box.append(content)
            except Exception as e:
                QMessageBox.warning(self, "错误", f"无法打开文件: {str(e)}")
            
    def play_audio(self):
        """播放音频按钮处理"""
        current_item = self.audio_list.currentItem()
        if current_item:
            self.play_selected_audio(current_item)
            
    def pause_audio(self):
        """暂停音频播放"""
        try:
            if hasattr(self, 'current_audio_process') and self.current_audio_process:
                if sys.platform == "darwin":  # macOS
                    # macOS的afplay不支持暂停，只能停止
                    self.current_audio_process.terminate()
                    self.current_audio_process = None
                    print("音频播放已停止（macOS不支持暂停）")
                elif sys.platform == "linux":  # Linux
                    # 发送SIGSTOP信号暂停进程
                    self.current_audio_process.send_signal(signal.SIGSTOP)
                    print("音频播放已暂停")
                elif sys.platform == "win32":  # Windows
                    # Windows需要使用不同的方法
                    print("Windows暂停功能待实现")
            else:
                print("没有正在播放的音频")
        except Exception as e:
            print(f"暂停音频失败: {str(e)}")
        
    def stop_audio(self):
        """停止音频播放"""
        try:
            if hasattr(self, 'current_audio_process') and self.current_audio_process:
                self.current_audio_process.terminate()
                self.current_audio_process = None
                print("音频播放已停止")
                
                # 停止音频播放可视化
                if pg:
                    self.is_playing_tts = False
                    self.is_playing_audio = False  # 重置历史音频播放状态
                    if not self.is_listening:
                        self.visualization_timer.stop()
            else:
                print("没有正在播放的音频")
        except Exception as e:
            print(f"停止音频失败: {str(e)}")
        
    def restart_wake_word_detection(self):
        """重新开始唤醒词检测"""
        if self.wake_word_detector.isRunning():
            self.wake_word_detector.stop()
            
        # 等待一小段时间后重新开始
        QTimer.singleShot(1000, lambda: (
            self.wake_word_detector.start(),
            self.status_label.setText("状态: 监听中"),
            self.conversation_box.append("重新开始监听唤醒词...\n")
        ))
        
    def resume_wake_word_detection(self):
        """恢复唤醒词检测（更平滑的方式）"""
        if not self.wake_word_detector.isRunning():
            self.wake_word_detector.start()
            self.status_label.setText("状态: 监听中")
            # 不在对话框中显示恢复消息，避免过多的日志
        
    def on_error(self, error_msg):
        """错误处理"""
        self.status_label.setText("状态: 错误")
        self.conversation_box.append(f"错误: {error_msg}\n")
        self.breathing_circle.stop_animation()
        
        # 播放错误音效
        if self.sound_effects.is_enabled():
            self.sound_effects.play_error()
        
        # 如果是持续对话模式或者唤醒词检测按钮处于开启状态，重新开始监听
        if self.continuous_mode or (hasattr(self, 'toggle_button') and self.toggle_button.text() == "停止监听"):
            QTimer.singleShot(1000, self.resume_wake_word_detection)
        else:
            self.status_label.setText("状态: 待命")
            
    def open_settings(self):
        """打开设置对话框"""
        dialog = SettingsDialog(self)
        dialog.exec()
        
    def reload_llm_config(self):
        """重新加载LLM配置的快捷方法"""
        try:
            success, message = self.llm_handler.reload_config()
            if success:
                self.status_label.setText("状态: LLM配置已重新加载")
                print(message)
                # 显示临时状态消息
                QTimer.singleShot(3000, lambda: self.status_label.setText("状态: 待命"))
            else:
                self.status_label.setText("状态: LLM配置重新加载失败")
                print(f"错误: {message}")
                QTimer.singleShot(3000, lambda: self.status_label.setText("状态: 待命"))
        except Exception as e:
            error_msg = f"重新加载LLM配置失败: {str(e)}"
            self.status_label.setText("状态: 配置重新加载失败")
            print(f"错误: {error_msg}")
            QTimer.singleShot(3000, lambda: self.status_label.setText("状态: 待命"))
        
    def update_visualization(self):
        """更新声音可视化"""
        if not pg:
            return
            
        # 检查可视化组件是否存在
        if not hasattr(self, 'waveform_curve') or not hasattr(self, 'spectrum_curve'):
            print("可视化组件未初始化")
            return
            
        try:
            # 生成模拟数据用于演示
            if self.is_listening or self.is_playing_tts or self.is_playing_audio:
                # 模拟波形数据
                if hasattr(np, 'linspace'):
                    t = np.linspace(0, 1, 1000)
                    waveform_data = [np.sin(2 * np.pi * 5 * x) * np.random.random() * 0.5 for x in t]
                    self.waveform_curve.setData(waveform_data)
                    
                    # 模拟频谱数据
                    freqs = np.linspace(0, 8000, 500)
                    spectrum_data = [np.random.random() * np.exp(-f/2000) for f in freqs]
                    self.spectrum_curve.setData(freqs, spectrum_data)
                else:
                    # 简单的模拟数据
                    import random
                    waveform_data = [random.random() * 0.5 for _ in range(1000)]
                    spectrum_data = [random.random() * 0.3 for _ in range(500)]
                    self.waveform_curve.setData(waveform_data)
                    self.spectrum_curve.setData(list(range(500)), spectrum_data)
            else:
                # 显示平坦线
                if hasattr(np, 'zeros'):
                    self.waveform_curve.setData(np.zeros(1000))
                    self.spectrum_curve.setData(np.zeros(500))
                else:
                    self.waveform_curve.setData([0] * 1000)
                    self.spectrum_curve.setData([0] * 500)
                
        except Exception as e:
            print(f"可视化新出错: {str(e)}")
            
    def check_audio_status(self):
        """检查音频播放状态"""
        if self.is_playing_audio and hasattr(self, 'current_audio_process') and self.current_audio_process:
            # 检查音频进程是否还在运行
            if self.current_audio_process.poll() is not None:
                # 音频播放已结束
                self.is_playing_audio = False
                self.current_audio_process = None
                print("音频播放已完成")
                
                # 停止可视化（如果没有其他音频在播放）
                if pg and not self.is_listening and not self.is_playing_tts:
                    if hasattr(self, 'visualization_timer'):
                        self.visualization_timer.stop()
                    # 清空可视化数据
                    if hasattr(self, 'waveform_curve'):
                        if hasattr(np, 'zeros'):
                            self.waveform_curve.setData(np.zeros(1000))
                        else:
                            self.waveform_curve.setData([0] * 1000)
                    if hasattr(self, 'spectrum_curve'):
                        if hasattr(np, 'zeros'):
                            self.spectrum_curve.setData(np.zeros(500))
                        else:
                            self.spectrum_curve.setData([0] * 500)
            
    def stop_tts_visualization(self):
        """停止TTS播放可视化"""
        if pg and not self.is_listening:
            if hasattr(self, 'visualization_timer'):
                self.visualization_timer.stop()
            # 清空可视化数据
            if hasattr(self, 'waveform_curve'):
                if hasattr(np, 'zeros'):
                    self.waveform_curve.setData(np.zeros(1000))
                else:
                    self.waveform_curve.setData([0] * 1000)
            if hasattr(self, 'spectrum_curve'):
                if hasattr(np, 'zeros'):
                    self.spectrum_curve.setData(np.zeros(500))
                else:
                    self.spectrum_curve.setData([0] * 500)
            
    def closeEvent(self, event):
        """关闭事件处理"""
        # 停止所有线程和定时器
        if hasattr(self, 'wake_word_detector') and self.wake_word_detector.isRunning():
            self.wake_word_detector.stop()
            
        if hasattr(self, 'visualization_timer'):
            self.visualization_timer.stop()
            
        # 清理工作线程
        self.cleanup_worker_thread()
        
        # 清理Worker对象
        if hasattr(self, 'worker'):
            self.worker.stop_recording()  # 停止录音
        
        # 清理音效系统进程
        if hasattr(self, 'sound_effects'):
            self.sound_effects.cleanup_processes()
            
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # 设置应用图标
    icon_path = os.path.join(os.path.dirname(__file__), '..', 'app_icon.png')
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    
    window = VoiceAssistantApp()
    window.show()
    sys.exit(app.exec())