# sound_effects.py
import os
import sys
import subprocess
import threading
import atexit
import signal

try:
    from PyQt6.QtCore import QObject, pyqtSignal
except ImportError:
    # 如果PyQt6不可用，创建基础类
    class QObject:
        def __init__(self):
            pass
    
    class pyqtSignal:
        def __init__(self, *args):
            pass

class SoundEffectsManager(QObject):
    """音效管理器 - 为各个操作环节提供音效提示"""
    
    def __init__(self):
        super().__init__()
        self.sounds_dir = os.path.join(os.path.dirname(__file__), '..', 'sounds')
        self.active_processes = []  # 跟踪活跃的音频播放进程
        self.process_lock = threading.Lock()  # 线程锁保护进程列表
        self.ensure_sounds_directory()
        self.create_default_sounds()
        # 注册退出时的清理函数
        atexit.register(self.cleanup_processes)
        # 注册信号处理器确保强制退出时也能清理
        self._setup_signal_handlers()
        
    def _setup_signal_handlers(self):
        """设置信号处理器确保程序退出时清理音频进程"""
        def signal_handler(signum, frame):
            self.cleanup_processes()
        
        # 注册常见的退出信号
        try:
            signal.signal(signal.SIGINT, signal_handler)   # Ctrl+C
            signal.signal(signal.SIGTERM, signal_handler)  # 终止信号
            if hasattr(signal, 'SIGHUP'):
                signal.signal(signal.SIGHUP, signal_handler)   # 挂起信号
        except (OSError, ValueError):
            # 在某些环境下可能无法设置信号处理器
            pass
    
    def ensure_sounds_directory(self):
        """确保音效目录存在"""
        os.makedirs(self.sounds_dir, exist_ok=True)
        
    def create_default_sounds(self):
        """创建默认音效文件（使用系统音效或生成简单音效）"""
        # 定义音效文件映射
        self.sound_files = {
            'startup': os.path.join(self.sounds_dir, 'startup.wav'),
            'wake_word_start': os.path.join(self.sounds_dir, 'wake_word_start.wav'),
            'wake_word_detected': os.path.join(self.sounds_dir, 'wake_word_detected.wav'),
            'recording_start': os.path.join(self.sounds_dir, 'recording_start.wav'),
            'recording_stop': os.path.join(self.sounds_dir, 'recording_stop.wav'),
            'processing': os.path.join(self.sounds_dir, 'processing.wav'),
            'response_ready': os.path.join(self.sounds_dir, 'response_ready.wav'),
            'error': os.path.join(self.sounds_dir, 'error.wav'),
            'success': os.path.join(self.sounds_dir, 'success.wav')
        }
        
        # 如果音效文件不存在，创建简单的音效
        for sound_name, sound_path in self.sound_files.items():
            if not os.path.exists(sound_path):
                self.create_simple_sound(sound_name, sound_path)
                
    def create_simple_sound(self, sound_name, sound_path):
        """创建简单的音效文件"""
        try:
            try:
                import numpy as np
            except ImportError:
                print(f"警告: numpy不可用，跳过创建音效文件 {sound_name}")
                return
            import wave
            
            # 音频参数
            sample_rate = 44100
            duration = 0.3  # 默认0.3秒
            
            # 根据音效类型生成不同的音调
            sound_configs = {
                'startup': {'freq': [440, 554, 659], 'duration': 0.8},  # C-E-G和弦
                'wake_word_start': {'freq': [523], 'duration': 0.2},  # C音
                'wake_word_detected': {'freq': [659, 784], 'duration': 0.4},  # E-G音
                'recording_start': {'freq': [784], 'duration': 0.2},  # G音
                'recording_stop': {'freq': [659], 'duration': 0.2},  # E音
                'processing': {'freq': [440], 'duration': 0.1},  # A音，短促
                'response_ready': {'freq': [523, 659, 784], 'duration': 0.6},  # C-E-G
                'error': {'freq': [220, 196], 'duration': 0.5},  # 低音，不和谐
                'success': {'freq': [523, 659, 784, 1047], 'duration': 0.8}  # 上升音阶
            }
            
            config = sound_configs.get(sound_name, {'freq': [440], 'duration': 0.3})
            frequencies = config['freq']
            duration = config['duration']
            
            # 生成音频数据
            t = np.linspace(0, duration, int(sample_rate * duration), False)
            audio_data = np.zeros_like(t)
            
            # 叠加多个频率
            for freq in frequencies:
                wave_data = np.sin(2 * np.pi * freq * t)
                # 添加包络，避免突然开始和结束
                envelope = np.exp(-t * 3)  # 指数衰减
                if sound_name in ['startup', 'response_ready', 'success']:
                    envelope = np.ones_like(t)  # 持续音效不衰减
                audio_data += wave_data * envelope
            
            # 归一化并转换为16位整数
            audio_data = audio_data / len(frequencies)  # 避免叠加后音量过大
            audio_data = np.clip(audio_data, -1, 1)
            audio_data = (audio_data * 32767).astype(np.int16)
            
            # 保存为WAV文件
            with wave.open(sound_path, 'wb') as wav_file:
                wav_file.setnchannels(1)  # 单声道
                wav_file.setsampwidth(2)  # 16位
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(audio_data.tobytes())
                
            print(f"创建音效文件: {sound_name} -> {sound_path}")
            
        except Exception as e:
            print(f"创建音效文件失败 {sound_name}: {e}")
            # 如果无法创建音效文件，创建一个空文件作为占位符
            with open(sound_path, 'w') as f:
                f.write("# 音效文件占位符")
                
    def play_sound(self, sound_name, volume=0.5):
        """播放指定的音效"""
        if sound_name not in self.sound_files:
            print(f"未知音效: {sound_name}")
            return
            
        sound_path = self.sound_files[sound_name]
        if not os.path.exists(sound_path) or os.path.getsize(sound_path) < 100:
            print(f"音效文件不存在或无效: {sound_path}")
            return
            
        # 在新线程中播放音效，避免阻塞主线程
        def play_in_thread():
            process = None
            try:
                if sys.platform == "darwin":  # macOS
                    # 使用afplay播放，设置音量
                    process = subprocess.Popen(["afplay", "-v", str(volume), sound_path], 
                                             stdout=subprocess.DEVNULL, 
                                             stderr=subprocess.DEVNULL)
                elif sys.platform == "linux":  # Linux
                    process = subprocess.Popen(["aplay", sound_path], 
                                             stdout=subprocess.DEVNULL, 
                                             stderr=subprocess.DEVNULL)
                elif sys.platform == "win32":  # Windows
                    import winsound
                    winsound.PlaySound(sound_path, winsound.SND_FILENAME | winsound.SND_ASYNC)
                    return  # Windows异步播放，无需管理进程
                
                if process:
                    # 添加到活跃进程列表
                    with self.process_lock:
                        self.active_processes.append(process)
                    
                    # 等待进程完成
                    process.wait()
                    
                    # 从活跃进程列表中移除
                    with self.process_lock:
                        if process in self.active_processes:
                            self.active_processes.remove(process)
                            
            except Exception as e:
                print(f"播放音效失败 {sound_name}: {e}")
                if process and process in self.active_processes:
                    with self.process_lock:
                        self.active_processes.remove(process)
                
        thread = threading.Thread(target=play_in_thread, daemon=True)
        thread.start()
    
    def cleanup_processes(self):
        """清理所有活跃的音频播放进程"""
        with self.process_lock:
            for process in self.active_processes[:]:
                try:
                    if process.poll() is None:  # 进程仍在运行
                        process.terminate()  # 优雅终止
                        try:
                            process.wait(timeout=1)  # 等待1秒
                        except subprocess.TimeoutExpired:
                            process.kill()  # 强制终止
                except Exception as e:
                    print(f"清理音频进程时出错: {e}")
            self.active_processes.clear()
        
    # 便捷方法
    def play_startup(self):
        """播放启动音效"""
        self.play_sound('startup', volume=0.3)
        
    def play_wake_word_start(self):
        """播放开始监听唤醒词音效"""
        self.play_sound('wake_word_start', volume=0.4)
        
    def play_wake_word_detected(self):
        """播放检测到唤醒词音效"""
        self.play_sound('wake_word_detected', volume=0.6)
        
    def play_recording_start(self):
        """播放开始录音音效"""
        self.play_sound('recording_start', volume=0.5)
        
    def play_recording_stop(self):
        """播放停止录音音效"""
        self.play_sound('recording_stop', volume=0.5)
        
    def play_processing(self):
        """播放处理中音效"""
        self.play_sound('processing', volume=0.3)
        
    def play_response_ready(self):
        """播放回复准备就绪音效"""
        self.play_sound('response_ready', volume=0.4)
        
    def play_error(self):
        """播放错误音效"""
        self.play_sound('error', volume=0.6)
        
    def play_success(self):
        """播放成功音效"""
        self.play_sound('success', volume=0.4)
        
    def set_volume(self, volume):
        """设置全局音量（0.0-1.0）"""
        self.global_volume = max(0.0, min(1.0, volume))
        
    def is_enabled(self):
        """检查音效是否启用"""
        # 可以从环境变量或配置文件读取
        return os.getenv('SOUND_EFFECTS_ENABLED', 'true').lower() == 'true'