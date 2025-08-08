# wake_word_detector.py
import pyaudio
import wave
import tempfile
import os
from PyQt6.QtCore import QThread, pyqtSignal
from faster_whisper import WhisperModel
import time

class WakeWordDetector(QThread):
    wake_word_detected = pyqtSignal()
    
    def __init__(self, wake_words=["小助手", "你好", "助手"]):
        super().__init__()
        self.wake_words = [word.lower() for word in wake_words]
        self.is_running = False
        
        # 初始化轻量级 Whisper 模型用于唤醒词检测
        print("正在加载唤醒词检测模型...")
        self.whisper_model = WhisperModel("tiny", device="cpu", compute_type="int8")
        print("唤醒词检测模型加载完毕")
        
        # 音频录制参数
        self.chunk = 1024
        self.format = pyaudio.paInt16
        self.channels = 1
        self.rate = 16000
        self.record_seconds = 2  # 每2秒检测一次
        
    def find_input_device(self, audio):
        """查找合适的音频输入设备"""
        input_devices = []
        for i in range(audio.get_device_count()):
            info = audio.get_device_info_by_index(i)
            if info['maxInputChannels'] > 0:
                input_devices.append(i)
        
        # 优先选择USB设备
        for i in input_devices:
            info = audio.get_device_info_by_index(i)
            if info['maxInputChannels'] > 0 and "USB" in info['name']:
                return i
        
        # 如果没有USB设备，选择第一个输入设备
        if input_devices:
            return input_devices[0]
        
        # 如果没有输入设备，返回None
        return None

    def run(self):
        self.is_running = True
        audio = pyaudio.PyAudio()
        
        # 查找输入设备
        input_device_index = self.find_input_device(audio)
        if input_device_index is None:
            print("未找到可用的音频输入设备")
            audio.terminate()
            return
        
        print(f"使用音频输入设备: {input_device_index}")
        
        print("开始监听唤醒词...")
        
        while self.is_running:
            stream = None
            try:
                # 每次循环都重新打开音频流
                stream = audio.open(
                    format=self.format,
                    channels=self.channels,
                    rate=self.rate,
                    input=True,
                    input_device_index=input_device_index,
                    frames_per_buffer=self.chunk
                )
                
                # 录制短音频片段
                frames = []
                for _ in range(0, int(self.rate / self.chunk * self.record_seconds)):
                    if not self.is_running:
                        break
                    try:
                        data = stream.read(self.chunk)
                        frames.append(data)
                    except Exception as e:
                        # 检查是否是缓冲区溢出错误
                        if "overflow" in str(e).lower():
                            print(f"录音警告: {e} (已忽略)")
                            # 继续读取而不中断
                            continue
                        else:
                            print(f"录音错误: {e}")
                            break
                
                # 关闭音频流
                if stream:
                    stream.stop_stream()
                    stream.close()
                
                if not self.is_running:
                    break
                
                # 保存临时音频文件
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
                    temp_filename = temp_file.name
                    
                wf = wave.open(temp_filename, 'wb')
                wf.setnchannels(self.channels)
                wf.setsampwidth(audio.get_sample_size(self.format))
                wf.setframerate(self.rate)
                wf.writeframes(b''.join(frames))
                wf.close()
                
                # 使用 Whisper 识别音频，指定语言为中文
                try:
                    segments, _ = self.whisper_model.transcribe(temp_filename, beam_size=1, language="zh")
                    text = "".join(segment.text for segment in segments).lower().strip()
                    
                    # 检查是否包含唤醒词
                    for wake_word in self.wake_words:
                        if wake_word in text:
                            print(f"检测到唤醒词: {wake_word} (识别文本: {text})")
                            self.wake_word_detected.emit()
                            time.sleep(1)  # 避免重复触发
                            break
                            
                except Exception as e:
                    print(f"语音识别错误: {e}")
                
                # 清理临时文件
                try:
                    os.unlink(temp_filename)
                except:
                    pass
                    
            except Exception as e:
                print(f"录音错误: {e}")
                # 确保流被关闭
                if stream:
                    try:
                        stream.stop_stream()
                        stream.close()
                    except:
                        pass
                time.sleep(0.1)
        
        audio.terminate()
        print("唤醒词检测已停止")
    
    def stop(self):
        self.is_running = False
        # 等待线程结束，最多等待5秒
        if self.isRunning():
            self.wait(5000)