#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
水平布局GUI界面 - 16:9横屏优化版本
左侧：示波器和控制面板
右侧：文本输入输出区域
"""

import os

try:
    import numpy as np
except ImportError:
    print("警告: numpy未安装")
    np = None

try:
    from PyQt6.QtWidgets import (QVBoxLayout, QHBoxLayout, QTextEdit, QPushButton, 
                                QWidget, QLabel, QFrame, QLineEdit, QListWidget, 
                                QListWidgetItem, QSizePolicy, QSplitter)
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QIcon
except ImportError:
    print("警告: PyQt6未安装")
    
try:
    import pyqtgraph as pg
except ImportError:
    print("警告: pyqtgraph未安装")
    pg = None

class HorizontalLayoutMixin:
    """
    水平布局混入类，用于替换原有的垂直布局
    """
    
    def init_horizontal_ui(self):
        """
        初始化水平布局的UI界面
        """
        # 设置窗口属性
        self.setWindowTitle("智能语音助手 - 16:9横屏版")
        self.setGeometry(100, 100, 1600, 900)  # 16:9比例
        
        # 设置应用图标
        icon_path = os.path.join(os.path.dirname(__file__), '..', 'app_icon.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # 应用样式表
        self.setStyleSheet(self._get_horizontal_stylesheet())
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主水平布局
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(15)
        central_widget.setLayout(main_layout)
        
        # 创建分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)
        
        # 左侧面板：示波器和控制区域
        left_panel = self._create_left_panel()
        splitter.addWidget(left_panel)
        
        # 右侧面板：文本输入输出区域
        right_panel = self._create_right_panel()
        splitter.addWidget(right_panel)
        
        # 设置分割器比例 (左侧40%, 右侧60%)
        splitter.setSizes([640, 960])
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 3)
        
    def _create_left_panel(self):
        """
        创建左侧面板：示波器和控制区域
        """
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(5, 5, 5, 5)
        left_layout.setSpacing(10)
        left_widget.setLayout(left_layout)
        
        # 标题区域（压缩）
        title_frame = self._create_title_section()
        left_layout.addWidget(title_frame, 0)  # 不分配额外空间
        
        # 状态面板
        status_panel = self._create_status_panel()
        left_layout.addWidget(status_panel, 0)  # 不分配额外空间
        
        # 声音可视化面板（示波器）- 主要显示区域
        visualization_panel = self._create_visualization_panel()
        left_layout.addWidget(visualization_panel, 3)  # 分配更多空间
        
        # 控制按钮区域
        control_panel = self._create_control_panel()
        left_layout.addWidget(control_panel, 0)  # 不分配额外空间
        
        # 音频控制面板
        audio_control_panel = self._create_audio_control_panel()
        left_layout.addWidget(audio_control_panel, 0)  # 不分配额外空间
        
        return left_widget
    
    def _create_right_panel(self):
        """
        创建右侧面板：文本输入输出区域
        """
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(5, 5, 5, 5)
        right_layout.setSpacing(10)
        right_widget.setLayout(right_layout)
        
        # 对话显示区域
        conversation_panel = self._create_conversation_panel()
        right_layout.addWidget(conversation_panel, 1)  # 进一步减少对话区域占用空间
        
        # 文本输入区域
        text_input_panel = self._create_text_input_panel()
        right_layout.addWidget(text_input_panel)
        
        # 历史记录区域（扩大）
        history_panel = self._create_history_panel()
        right_layout.addWidget(history_panel, 4)  # 大幅增加历史记录区域占用空间
        
        return right_widget
    
    def _create_title_section(self):
        """
        创建标题区域
        """
        title_frame = QFrame()
        title_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ecf0f1, stop:1 #bdc3c7);
                border: 2px solid #3498db;
                border-radius: 8px;
                padding: 3px;
                max-height: 35px;
                min-height: 35px;
            }
        """)
        title_layout = QHBoxLayout()
        title_layout.setContentsMargins(3, 1, 3, 1)
        title_frame.setLayout(title_layout)
        
        # 标题标签
        title_label = QLabel("智能语音助手")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("""
            font-size: 12px;
            font-weight: bold;
            color: #ffffff;
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3498db, stop:1 #2980b9);
            border: none;
            border-radius: 4px;
            padding: 2px 8px;
        """)
        title_layout.addWidget(title_label)
        
        # 呼吸圆圈动画
        if hasattr(self, 'breathing_circle'):
            self.breathing_circle.hide()
            title_layout.addWidget(self.breathing_circle)
        
        return title_frame
    
    def _create_status_panel(self):
        """
        创建状态面板
        """
        status_panel = QFrame()
        status_panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #cccccc;
                border-radius: 6px;
                padding: 8px;
            }
        """)
        status_layout = QHBoxLayout()
        status_layout.setContentsMargins(10, 5, 10, 5)
        status_panel.setLayout(status_layout)
        
        self.status_label = QLabel("状态: 待命")
        self.status_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #2c3e50;
            border: none;
        """)
        status_layout.addWidget(self.status_label)
        
        return status_panel
    
    def _create_visualization_panel(self):
        """
        创建声音可视化面板（示波器）
        """
        visualization_panel = QFrame()
        visualization_panel.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                border: 2px solid #3498db;
                border-radius: 10px;
                padding: 10px;
            }
        """)
        visualization_layout = QVBoxLayout()
        visualization_layout.setContentsMargins(10, 10, 10, 10)
        visualization_layout.setSpacing(10)
        visualization_panel.setLayout(visualization_layout)
        
        # 可视化标签
        visualization_label = QLabel("声音可视化")
        visualization_label.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #ecf0f1;
            background-color: #3498db;
            padding: 6px;
            border-radius: 4px;
            qproperty-alignment: AlignCenter;
            border: none;
        """)
        visualization_layout.addWidget(visualization_label)
        
        # 波形图容器
        waveform_container = self._create_waveform_container()
        visualization_layout.addWidget(waveform_container)
        
        # 频谱图容器
        spectrum_container = self._create_spectrum_container()
        visualization_layout.addWidget(spectrum_container)
        
        return visualization_panel
    
    def _create_waveform_container(self):
        """
        创建波形图容器
        """
        waveform_container = QFrame()
        waveform_container.setStyleSheet("""
            QFrame {
                background-color: #34495e;
                border: 1px solid #7f8c8d;
                border-radius: 6px;
                padding: 8px;
            }
        """)
        waveform_layout = QVBoxLayout()
        waveform_layout.setContentsMargins(5, 5, 5, 5)
        waveform_container.setLayout(waveform_layout)
        
        # 波形图标题
        waveform_title = QLabel("波形图 (Waveform)")
        waveform_title.setStyleSheet("""
            font-size: 12px;
            font-weight: bold;
            color: #ecf0f1;
            qproperty-alignment: AlignCenter;
            border: none;
        """)
        waveform_layout.addWidget(waveform_title)
        
        # 创建波形图
        if pg:
            self.waveform_plot = pg.PlotWidget()
            self.waveform_plot.setBackground(None)
            self.waveform_plot.setTitle("实时波形", color='#ecf0f1', size='10pt')
            self.waveform_plot.setLabel('left', '振幅', color='#ecf0f1', size='8pt')
            self.waveform_plot.setLabel('bottom', '时间', color='#ecf0f1', size='8pt')
            self.waveform_plot.showGrid(x=True, y=True, alpha=0.3)
            self.waveform_plot.setStyleSheet("border: none;")
            self.waveform_plot.setMinimumHeight(150)
            self.waveform_curve = self.waveform_plot.plot(pen=pg.mkPen('#3498db', width=2))
            waveform_layout.addWidget(self.waveform_plot)
        else:
            # 如果pyqtgraph不可用，显示提示信息
            no_pg_label = QLabel("pyqtgraph未安装，无法显示波形图")
            no_pg_label.setStyleSheet("""
                font-size: 12px;
                color: #e74c3c;
                qproperty-alignment: AlignCenter;
                border: 1px solid #e74c3c;
                border-radius: 4px;
                padding: 20px;
            """)
            no_pg_label.setMinimumHeight(150)
            waveform_layout.addWidget(no_pg_label)
        
        return waveform_container
    
    def _create_spectrum_container(self):
        """
        创建频谱图容器
        """
        spectrum_container = QFrame()
        spectrum_container.setStyleSheet("""
            QFrame {
                background-color: #34495e;
                border: 1px solid #7f8c8d;
                border-radius: 6px;
                padding: 8px;
            }
        """)
        spectrum_layout = QVBoxLayout()
        spectrum_layout.setContentsMargins(5, 5, 5, 5)
        spectrum_container.setLayout(spectrum_layout)
        
        # 频谱图标题
        spectrum_title = QLabel("频谱图 (Spectrum)")
        spectrum_title.setStyleSheet("""
            font-size: 12px;
            font-weight: bold;
            color: #ecf0f1;
            qproperty-alignment: AlignCenter;
            border: none;
        """)
        spectrum_layout.addWidget(spectrum_title)
        
        # 创建频谱图
        if pg:
            self.spectrum_plot = pg.PlotWidget()
            self.spectrum_plot.setBackground(None)
            self.spectrum_plot.setTitle("频谱分析", color='#ecf0f1', size='10pt')
            self.spectrum_plot.setLabel('left', '幅度', color='#ecf0f1', size='8pt')
            self.spectrum_plot.setLabel('bottom', '频率 (Hz)', color='#ecf0f1', size='8pt')
            self.spectrum_plot.showGrid(x=True, y=True, alpha=0.3)
            self.spectrum_plot.setStyleSheet("border: none;")
            self.spectrum_plot.setMinimumHeight(150)
            self.spectrum_curve = self.spectrum_plot.plot(pen=pg.mkPen('#e74c3c', width=2))
            spectrum_layout.addWidget(self.spectrum_plot)
        else:
            # 如果pyqtgraph不可用，显示提示信息
            no_pg_label = QLabel("pyqtgraph未安装，无法显示频谱图")
            no_pg_label.setStyleSheet("""
                font-size: 12px;
                color: #e74c3c;
                qproperty-alignment: AlignCenter;
                border: 1px solid #e74c3c;
                border-radius: 4px;
                padding: 20px;
            """)
            no_pg_label.setMinimumHeight(150)
            spectrum_layout.addWidget(no_pg_label)
        
        return spectrum_container
    
    def _create_control_panel(self):
        """
        创建主要控制按钮面板
        """
        control_panel = QFrame()
        control_panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        control_layout = QVBoxLayout()
        control_layout.setContentsMargins(10, 10, 10, 10)
        control_layout.setSpacing(8)
        control_panel.setLayout(control_layout)
        
        # 控制标签
        control_label = QLabel("主要控制")
        control_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #2c3e50;
            border: none;
        """)
        control_layout.addWidget(control_label)
        
        # 开始监听按钮
        self.toggle_button = QPushButton("开始监听")
        self.toggle_button.setMinimumHeight(40)
        self.toggle_button.clicked.connect(self.toggle_wake_word_detection)
        icon_path = os.path.join(os.path.dirname(__file__), '..', 'icons', 'listen.png')
        if os.path.exists(icon_path):
            self.toggle_button.setIcon(QIcon(icon_path))
        control_layout.addWidget(self.toggle_button)
        
        # 录音并处理按钮
        self.record_button = QPushButton("录音并处理")
        self.record_button.setMinimumHeight(40)
        self.record_button.clicked.connect(self.record_and_process)
        icon_path = os.path.join(os.path.dirname(__file__), '..', 'icons', 'mic.png')
        if os.path.exists(icon_path):
            self.record_button.setIcon(QIcon(icon_path))
        control_layout.addWidget(self.record_button)
        
        # 持续对话模式按钮
        self.continuous_mode_button = QPushButton("持续对话: 关")
        self.continuous_mode_button.setMinimumHeight(40)
        self.continuous_mode_button.clicked.connect(self.toggle_continuous_mode)
        control_layout.addWidget(self.continuous_mode_button)
        
        return control_panel
    
    def _create_audio_control_panel(self):
        """
        创建音频控制面板
        """
        audio_control_panel = QFrame()
        audio_control_panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        audio_control_layout = QVBoxLayout()
        audio_control_layout.setContentsMargins(10, 10, 10, 10)
        audio_control_layout.setSpacing(8)
        audio_control_panel.setLayout(audio_control_layout)
        
        # 音频控制标签
        audio_control_label = QLabel("音频控制")
        audio_control_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #2c3e50;
            border: none;
        """)
        audio_control_layout.addWidget(audio_control_label)
        
        # 音频控制按钮行
        button_row1 = QHBoxLayout()
        button_row1.setSpacing(5)
        
        # 播放按钮
        self.play_button = QPushButton("播放")
        self.play_button.setObjectName("audioControl")
        self.play_button.clicked.connect(self.play_audio)
        icon_path = os.path.join(os.path.dirname(__file__), '..', 'icons', 'play.png')
        if os.path.exists(icon_path):
            self.play_button.setIcon(QIcon(icon_path))
        button_row1.addWidget(self.play_button)
        
        # 暂停按钮
        self.pause_button = QPushButton("暂停")
        self.pause_button.setObjectName("audioControl")
        self.pause_button.clicked.connect(self.pause_audio)
        icon_path = os.path.join(os.path.dirname(__file__), '..', 'icons', 'pause.png')
        if os.path.exists(icon_path):
            self.pause_button.setIcon(QIcon(icon_path))
        button_row1.addWidget(self.pause_button)
        
        audio_control_layout.addLayout(button_row1)
        
        # 第二行按钮
        button_row2 = QHBoxLayout()
        button_row2.setSpacing(5)
        
        # 停止按钮
        self.stop_audio_button = QPushButton("停止")
        self.stop_audio_button.setObjectName("audioControl")
        self.stop_audio_button.clicked.connect(self.stop_audio)
        icon_path = os.path.join(os.path.dirname(__file__), '..', 'icons', 'stop.png')
        if os.path.exists(icon_path):
            self.stop_audio_button.setIcon(QIcon(icon_path))
        button_row2.addWidget(self.stop_audio_button)
        
        # 设置按钮
        self.settings_button = QPushButton("设置")
        self.settings_button.setObjectName("settingsButton")
        self.settings_button.clicked.connect(self.open_settings)
        icon_path = os.path.join(os.path.dirname(__file__), '..', 'icons', 'settings.png')
        if os.path.exists(icon_path):
            self.settings_button.setIcon(QIcon(icon_path))
        button_row2.addWidget(self.settings_button)
        
        audio_control_layout.addLayout(button_row2)
        
        # 第三行按钮
        button_row3 = QHBoxLayout()
        button_row3.setSpacing(5)
        
        # 重新加载LLM配置按钮
        self.reload_llm_button = QPushButton("重载LLM")
        self.reload_llm_button.setObjectName("audioControl")
        self.reload_llm_button.clicked.connect(self.reload_llm_config)
        self.reload_llm_button.setToolTip("重新加载LLM配置")
        button_row3.addWidget(self.reload_llm_button)
        
        # 占位按钮（保持布局对称）
        placeholder_button = QPushButton("")
        placeholder_button.setObjectName("audioControl")
        placeholder_button.setEnabled(False)
        placeholder_button.setVisible(False)
        button_row3.addWidget(placeholder_button)
        
        audio_control_layout.addLayout(button_row3)
        
        return audio_control_panel
    
    def _create_conversation_panel(self):
        """
        创建对话显示面板（最大化区域）
        """
        conversation_panel = QFrame()
        conversation_panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        conversation_layout = QVBoxLayout()
        conversation_layout.setContentsMargins(10, 10, 10, 10)
        conversation_layout.setSpacing(10)
        conversation_panel.setLayout(conversation_layout)
        
        # 对话标签
        conversation_label = QLabel("对话记录")
        conversation_label.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #2c3e50;
            border: none;
        """)
        conversation_layout.addWidget(conversation_label)
        
        # 对话框（最大化）
        self.conversation_box = QTextEdit()
        self.conversation_box.setReadOnly(True)
        self.conversation_box.setMinimumHeight(400)  # 设置最小高度
        self.conversation_box.setStyleSheet("""
            QTextEdit {
                font-size: 14px;
                color: #333333;
                background-color: #f8f9fa;
                border: 1px solid #e9ecef;
                border-radius: 6px;
                padding: 10px;
            }
        """)
        conversation_layout.addWidget(self.conversation_box)
        
        return conversation_panel
    
    def _create_text_input_panel(self):
        """
        创建文本输入面板
        """
        text_input_panel = QFrame()
        text_input_panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        text_input_layout = QVBoxLayout()
        text_input_layout.setContentsMargins(10, 10, 10, 10)
        text_input_layout.setSpacing(10)
        text_input_panel.setLayout(text_input_layout)
        
        # 文本输入标签
        text_input_label = QLabel("文本聊天")
        text_input_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #2c3e50;
            border: none;
        """)
        text_input_layout.addWidget(text_input_label)
        
        # 输入框和发送按钮的水平布局
        input_row = QHBoxLayout()
        input_row.setSpacing(10)
        
        # 文本输入框
        self.text_input = QLineEdit()
        self.text_input.setPlaceholderText("输入您的问题...")
        self.text_input.returnPressed.connect(self.send_text_input)
        self.text_input.setStyleSheet("""
            QLineEdit {
                font-size: 14px;
                padding: 8px;
                border: 1px solid #cccccc;
                border-radius: 4px;
            }
        """)
        input_row.addWidget(self.text_input, 4)
        
        # 发送按钮
        self.send_button = QPushButton("发送")
        self.send_button.setObjectName("textButton")
        self.send_button.clicked.connect(self.send_text_input)
        self.send_button.setMinimumHeight(36)
        icon_path = os.path.join(os.path.dirname(__file__), '..', 'icons', 'send.png')
        if os.path.exists(icon_path):
            self.send_button.setIcon(QIcon(icon_path))
        input_row.addWidget(self.send_button, 1)
        
        text_input_layout.addLayout(input_row)
        
        return text_input_panel
    
    def _create_history_panel(self):
        """
        创建历史记录面板（包含音频文件和文本文件两个纵列）
        """
        history_panel = QFrame()
        history_panel.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 10px;
            }
        """)
        history_layout = QVBoxLayout()
        history_layout.setContentsMargins(10, 10, 10, 10)
        history_layout.setSpacing(8)
        history_panel.setLayout(history_layout)
        
        # 历史记录标签
        history_label = QLabel("历史记录")
        history_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #2c3e50;
            border: none;
        """)
        history_layout.addWidget(history_label)
        
        # 创建水平布局容器，包含两个纵列
        columns_layout = QHBoxLayout()
        columns_layout.setSpacing(10)
        
        # 左列：音频文件
        audio_column = self._create_audio_column()
        columns_layout.addWidget(audio_column)
        
        # 右列：文本文件
        text_column = self._create_text_column()
        columns_layout.addWidget(text_column)
        
        history_layout.addLayout(columns_layout)
        
        return history_panel
    
    def _create_audio_column(self):
        """
        创建音频文件列
        """
        audio_frame = QFrame()
        audio_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #fff3e0, stop:1 #ffe0b2);
                border: 2px solid #ff9800;
                border-radius: 6px;
                padding: 8px;
            }
        """)
        audio_layout = QVBoxLayout()
        audio_layout.setContentsMargins(8, 8, 8, 8)
        audio_layout.setSpacing(6)
        audio_frame.setLayout(audio_layout)
        
        # 音频文件标签
        audio_label = QLabel("音频文件")
        audio_label.setStyleSheet("""
            font-size: 12px;
            font-weight: bold;
            color: #e65100;
            background-color: rgba(255, 255, 255, 0.8);
            border: none;
            border-radius: 3px;
            padding: 2px 6px;
        """)
        audio_layout.addWidget(audio_label)
        
        # 音频文件列表
        self.audio_list = QListWidget()
        self.audio_list.itemDoubleClicked.connect(self.play_selected_audio)
        # 移除高度限制，让文件列表占用更多空间
        self.audio_list.setStyleSheet("""
            QListWidget {
                font-size: 14px;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                background-color: white;
                line-height: 1.5;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #f1f3f4;
                min-height: 24px;
            }
            QListWidget::item:selected {
                background-color: #e3f2fd;
                color: #1976d2;
            }
        """)
        audio_layout.addWidget(self.audio_list)
        
        return audio_frame
    
    def _create_text_column(self):
        """
        创建文本文件列
        """
        text_frame = QFrame()
        text_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #e8f5e8, stop:1 #c8e6c9);
                border: 2px solid #4caf50;
                border-radius: 6px;
                padding: 8px;
            }
        """)
        text_layout = QVBoxLayout()
        text_layout.setContentsMargins(8, 8, 8, 8)
        text_layout.setSpacing(6)
        text_frame.setLayout(text_layout)
        
        # 文本文件标签
        text_label = QLabel("文本文件")
        text_label.setStyleSheet("""
            font-size: 12px;
            font-weight: bold;
            color: #2e7d32;
            background-color: rgba(255, 255, 255, 0.8);
            border: none;
            border-radius: 3px;
            padding: 2px 6px;
        """)
        text_layout.addWidget(text_label)
        
        # 文本文件列表
        self.text_list = QListWidget()
        self.text_list.itemDoubleClicked.connect(self.view_selected_text)
        # 移除高度限制，让文件列表占用更多空间
        self.text_list.setStyleSheet("""
            QListWidget {
                font-size: 14px;
                border: 1px solid #dee2e6;
                border-radius: 4px;
                background-color: white;
                line-height: 1.5;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #f1f3f4;
                min-height: 24px;
            }
            QListWidget::item:selected {
                background-color: #e8f5e8;
                color: #2e7d32;
            }
        """)
        text_layout.addWidget(self.text_list)
        
        return text_frame
    
    def _get_horizontal_stylesheet(self):
        """
        获取水平布局的样式表
        """
        return """
            QMainWindow {
                background-color: #f5f5f5;
            }
            
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: bold;
                min-height: 32px;
            }
            
            QPushButton:hover {
                background-color: #2980b9;
            }
            
            QPushButton:pressed {
                background-color: #21618c;
            }
            
            QPushButton#stopButton {
                background-color: #e74c3c;
            }
            
            QPushButton#stopButton:hover {
                background-color: #c0392b;
            }
            
            QPushButton#textButton {
                background-color: #27ae60;
            }
            
            QPushButton#textButton:hover {
                background-color: #229954;
            }
            
            QPushButton#audioControl {
                background-color: #8e44ad;
                min-height: 28px;
                font-size: 12px;
            }
            
            QPushButton#audioControl:hover {
                background-color: #7d3c98;
            }
            
            QPushButton#settingsButton {
                background-color: #f39c12;
            }
            
            QPushButton#settingsButton:hover {
                background-color: #e67e22;
            }
            
            QLabel {
                color: #2c3e50;
            }
            
            QTextEdit {
                border: 1px solid #cccccc;
                border-radius: 6px;
                padding: 8px;
                font-size: 14px;
                background-color: white;
            }
            
            QLineEdit {
                border: 1px solid #cccccc;
                border-radius: 4px;
                padding: 8px;
                font-size: 14px;
                background-color: white;
            }
            
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
            
            QListWidget {
                border: 1px solid #cccccc;
                border-radius: 6px;
                background-color: white;
                font-size: 13px;
            }
            
            QListWidget::item {
                padding: 6px;
                border-bottom: 1px solid #eeeeee;
            }
            
            QListWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
            
            QListWidget::item:hover {
                background-color: #ecf0f1;
            }
            
            QSplitter::handle {
                background-color: #bdc3c7;
                width: 3px;
            }
            
            QSplitter::handle:hover {
                background-color: #95a5a6;
            }
        """