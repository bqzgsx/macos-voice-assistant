# stt_handler.py
from faster_whisper import WhisperModel

class STTHandler:
    def __init__(self, model_size="large-v3"):
        """
        初始化 Whisper 模型 for Apple Silicon
        device: "cpu" - 在macOS上，'cpu'会利用 Accelerate.framework 获得极佳性能。
        compute_type: "int8" or "float32" - int8 在 Apple Silicon 上速度更快。
        """
        print("正在加载 Whisper 模型 (Apple Silicon)...")
        # 关键修改点 - 添加语言参数以支持中文
        self.model = WhisperModel(model_size, device="cpu", compute_type="int8")
        print("Whisper 模型加载完毕。")

    def transcribe_audio(self, audio_path):
        """
        转录音频文件，指定语言为中文
        """
        # 添加language参数以确保识别中文
        segments, _ = self.model.transcribe(audio_path, beam_size=5, language="zh")
        text = "".join(segment.text for segment in segments)
        return text

# 测试代码
if __name__ == "__main__":
    # 测试代码可以在这里添加
    pass