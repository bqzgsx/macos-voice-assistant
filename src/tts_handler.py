# tts_handler.py
import edge_tts
import asyncio
import os
import tempfile

class TTSHandler:
    def __init__(self):
        # 从环境变量获取配置
        self.voice = os.getenv("TTS_VOICE", "zh-CN-XiaoxiaoNeural")
        self.rate = os.getenv("TTS_RATE", "+0%")
        self.volume = os.getenv("TTS_VOLUME", "+0%")
    
    async def text_to_speech(self, text, output_path=None):
        """
        将文本转换为语音并保存到指定路径或临时文件
        """
        try:
            # 如果没有指定输出路径，则创建临时文件
            if output_path is None:
                temp_file = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
                output_path = temp_file.name
                temp_file.close()
            else:
                # 确保输出目录存在
                output_dir = os.path.dirname(output_path)
                if not os.path.exists(output_dir):
                    os.makedirs(output_dir)
            
            # 使用 edge-tts 生成语音
            communicate = edge_tts.Communicate(text, self.voice, rate=self.rate, volume=self.volume)
            await communicate.save(output_path)
            return output_path
        except Exception as e:
            print(f"TTS错误: {e}")
            # 如果出错，删除临时文件
            try:
                if output_path and os.path.exists(output_path):
                    os.unlink(output_path)
            except:
                pass
            return None

# 测试代码
if __name__ == "__main__":
    # 测试代码可以在这里添加
    pass