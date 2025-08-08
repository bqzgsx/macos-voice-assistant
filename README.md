# 本地AI语音助手 (macOS版)

这是一个为搭载 Apple Silicon 芯片的 Mac 设备设计的本地 AI 语音助手项目。它利用 faster-whisper 进行语音识别，通过云端 LLM API 获取智能回复，并使用 edge-tts 将回复转换为语音。

## 功能特点

- **唤醒词检测**: 后台持续监听自定义唤醒词
- **语音识别**: 使用 faster-whisper 将语音转换为文字
- **智能回复**: 调用 LLM API 获取智能回复
- **语音合成**: 使用 edge-tts 将文字转换为语音
- **图形界面**: 基于 PyQt6 的用户友好界面
- **文件管理**: 自动保存音频和文本记录到指定文件夹
- **设置功能**: 可自定义语音角色、LLM配置、唤醒词等
- **地图服务**: 集成高德地图API，支持天气查询、路线规划、地点搜索等功能

## 技术架构

- **操作系统**: macOS (Sonoma 或更高版本)
- **芯片加速**: Apple Metal / Accelerate Framework
- **运行环境**: Python 3.11
- **GUI框架**: PyQt6
- **语音识别**: faster-whisper
- **文字转语音**: edge-tts
- **唤醒词引擎**: faster-whisper + 关键词匹配
- **LLM调用**: httpx
- **音频处理**: pyaudio
- **地图服务**: 高德地图API
- **环境管理**: venv
- **配置管理**: python-dotenv

## 环境准备

### 1. 安装 Homebrew 和系统依赖

```bash
# 安装 Homebrew
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 安装 Python 和 PortAudio
brew install python@3.11 portaudio
```

### 2. 创建项目目录和虚拟环境

```bash
# 创建项目目录
mkdir -p ~/Projects/MacVoiceAssistant
cd ~/Projects/MacVoiceAssistant

# 创建并激活虚拟环境
python3.11 -m venv venv
source venv/bin/activate

# 升级 pip
pip install --upgrade pip
```

### 3. 安装核心依赖

```bash
# 安装 PyTorch for Apple Silicon
pip install torch torchvision torchaudio

# 安装 faster-whisper
pip install faster-whisper

# 安装音频处理库
pip install numpy scipy

# 安装 TTS 工具
pip install edge-tts

# 安装 GUI 框架
pip install PyQt6

# 安装音频录制工具
pip install PyAudio

# 安装网络和配置工具
pip install httpx python-dotenv requests

# 安装表情符号处理库
pip install emoji
```

## 项目结构

```
.
├── .env                  # 配置文件
├── src/                  # 源代码目录
│   ├── __init__.py
│   ├── main_horizontal.py # 主程序（横版界面）
│   ├── stt_handler.py    # 语音识别模块
│   ├── wake_word_detector.py  # 唤醒词检测模块
│   ├── llm_handler.py    # LLM接口模块
│   ├── tts_handler.py    # 文字转语音模块
│   ├── gaode_api_handler.py  # 高德地图API处理模块
│   └── map_query_handler.py  # 地图查询处理模块
├── audio/                # 音频文件存储目录
├── Notes/                # 文本记录存储目录
├── icons/                # 按钮图标目录
├── app_icon.png          # 应用图标
├── window_icon.png       # 窗口图标
├── start_app.command     # 完整版启动脚本
├── start_app_simple.command  # 简化版启动脚本
├── README.md             # 项目说明文档
└── run_horizontal_gui.py # 横版GUI启动脚本
```

## 配置说明

复制 `.env` 文件并根据需要修改配置：

```bash
cp .env.example .env
```

主要配置项：
- `LLM_API_KEY`: LLM API 密钥
- `LLM_BASE_URL`: LLM API 基础URL
- `LLM_MODEL`: 使用的模型
- `WAKE_WORDS`: 唤醒词列表
- `WHISPER_MODEL_SIZE`: 语音识别模型大小
- `TTS_VOICE`: TTS声音设置
- `GAODE_API_KEY`: 高德地图API密钥（默认已提供）

## 运行项目

### 方法一：使用启动脚本（推荐）

双击运行 `start_app_simple.command` 文件即可启动程序。

### 方法二：命令行启动

```bash
# 激活虚拟环境
source ~/Projects/MacVoiceAssistant/venv/bin/activate

# 运行主程序
cd /Users/ruanbanqi/Documents/Program/bqzgsx-26
python src/main_horizontal.py
```

## 使用说明

1. **语音交互**：
   - 点击"开始监听"按钮启动唤醒词检测
   - 说出唤醒词（默认：小助手,你好,助手）触发语音识别
   - 或者点击"录音并处理"按钮直接录音

2. **文本交互**：
   - 在文本输入框中输入问题
   - 点击"发送"按钮或按回车键提交

3. **地图服务**：
   - 询问天气："北京天气怎么样？"
   - 路线规划："从北京站到天安门怎么去？"
   - 地点搜索："附近有什么好吃的餐厅？"
   - 程序会自动识别地图查询并调用高德地图API获取信息

4. **音频控制**：
   - 在历史语音文件列表中双击文件名播放
   - 使用"播放"、"暂停"、"停止"按钮控制音频播放

5. **设置功能**：
   - 点击"设置"按钮打开设置面板
   - 可修改语音角色、LLM配置、唤醒词等
   - 可删除音频和文本文件
   - 可测试麦克风功能

## 文件存储

- **音频文件**: 保存在 `audio` 文件夹中，文件名格式为 `audio_YYYYMMDD_HHMMSS.mp3`
- **文本记录**: 保存在 `Notes` 文件夹中，包括：
  - 用户输入记录：`input_YYYYMMDD_HHMMSS.md`
  - AI回复记录：`response_YYYYMMDD_HHMMSS.md`
  - 完整对话记录：`conversation_YYYYMMDD_HHMMSS.md`

## 注意事项

1. **麦克风权限**: 首次运行时需要授予麦克风访问权限
2. **模型下载**: 首次运行时会自动下载 Whisper 模型
3. **性能优化**: 在 M4 芯片上可实现流畅运行
4. **API配置**: 需要配置有效的 LLM API 密钥才能获得智能回复
5. **地图服务**: 高德地图API密钥已内置，可直接使用

## 故障排除

1. **麦克风无法访问**：
   - 检查系统隐私设置中的麦克风权限
   - 确保终端应用被允许访问麦克风

2. **程序启动失败**：
   - 确认虚拟环境已正确创建和激活
   - 检查所有依赖包是否已安装

3. **语音识别不准确**：
   - 在安静环境中使用
   - 检查麦克风是否正常工作

## 测试

```bash
# 测试各组件 (推荐)
python run_horizontal_gui.py

# 测试PyQt6环境
python src/main_horizontal.py

# 自动修复和运行
python fix_and_run.py
```

## 故障排除

### 常见问题

1. **PyQt6 GUI无法启动**
   ```
   qt.qpa.plugin: Could not find the Qt platform plugin "cocoa"
   ```
   - 解决方案：在本地macOS环境中运行，或使用命令行测试
   - 运行 `python run_horizontal_gui.py` 启动横版GUI

2. **缺少依赖包**
   ```
   ModuleNotFoundError: No module named 'PyQt6'
   ```
   - 解决方案：运行 `pip install -r requirements.txt`

3. **语法错误**
   - 已修复：main.py中的语法错误
   - 已修复：地图查询关键词不完整

### 快速修复

```bash
# 一键修复和测试
python fix_and_run.py

# 启动横版GUI
python run_horizontal_gui.py
```

### 文件说明

- `requirements.txt` - 项目依赖
- `FIXES.md` - 详细修复报告
- `run_horizontal_gui.py` - 横版GUI启动脚本
- `fix_and_run.py` - 自动修复脚本

## 进一步开发

1. 优化唤醒词检测算法
2. 添加更多语音命令功能
3. 改进用户界面体验
4. 增加本地模型支持
5. 扩展更多地图服务功能