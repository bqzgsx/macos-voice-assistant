# llm_handler.py
import os
import httpx
import re
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class LLMHandler:
    def __init__(self):
        self.load_config()
        
    def load_config(self):
        """加载或重新加载LLM配置"""
        # 重新加载环境变量
        load_dotenv(override=True)
        
        self.api_key = os.getenv("LLM_API_KEY")
        self.base_url = os.getenv("LLM_BASE_URL")
        self.model = os.getenv("LLM_MODEL")
        
        if not self.api_key or not self.base_url or not self.model:
            raise ValueError("缺少必要的LLM配置，请检查.env文件")
            
        print(f"LLM配置已加载: 模型={self.model}, API地址={self.base_url}")
        
    def reload_config(self):
        """重新加载配置的公共方法"""
        try:
            self.load_config()
            return True, "LLM配置重新加载成功"
        except Exception as e:
            return False, f"LLM配置重新加载失败: {str(e)}"
    
    def filter_response(self, text):
        """
        过滤回复内容，保留文字、数字和标点符号，去除表情符号和Markdown格式符号
        """
        if not text:
            return ""
        
        # 使用emoji库来过滤表情符号（如果安装了的话）
        try:
            import emoji
            # 移除所有emoji
            filtered_text = emoji.replace_emoji(text, '')
        except ImportError:
            # 如果没有安装emoji库，使用正则表达式近似过滤
            # 移除Unicode emoji范围的字符
            emoji_pattern = re.compile(
                "["
                "\U0001F600-\U0001F64F"  # emoticons
                "\U0001F300-\U0001F5FF"  # symbols & pictographs
                "\U0001F680-\U0001F6FF"  # transport & map symbols
                "\U0001F1E0-\U0001F1FF"  # flags (iOS)
                "\U00002702-\U000027B0"
                "\U000024C2-\U0001F251"
                "]+", 
                flags=re.UNICODE
            )
            filtered_text = emoji_pattern.sub(r'', text)
        
        # 移除Markdown格式符号
        # 移除粗体标记 **
        filtered_text = re.sub(r'\*\*', '', filtered_text)
        # 移除斜体标记 *（但保留那些可能是文本内容的一部分的星号）
        # 只移除单独的星号，不移除连续的星号（如**）
        filtered_text = re.sub(r'(?<!\*)\*(?!\*)', '', filtered_text)
        # 移除代码块标记 ```
        filtered_text = re.sub(r'```.*?```', '', filtered_text, flags=re.DOTALL)
        # 移除行内代码标记 `
        filtered_text = re.sub(r'`', '', filtered_text)
        # 移除链接标记 [text](url)
        filtered_text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', filtered_text)
        # 移除标题标记 #
        filtered_text = re.sub(r'^#+\s*', '', filtered_text, flags=re.MULTILINE)
        # 移除无序列表标记 -
        filtered_text = re.sub(r'^\s*-\s+', '', filtered_text, flags=re.MULTILINE)
        # 移除有序列表标记 1. 2. 等
        filtered_text = re.sub(r'^\s*\d+\.\s+', '', filtered_text, flags=re.MULTILINE)
        # 移除引用标记 >
        filtered_text = re.sub(r'^\s*>\s*', '', filtered_text, flags=re.MULTILINE)
        # 移除分隔线 ---
        filtered_text = re.sub(r'^\s*[-*_]{3,}\s*$', '', filtered_text, flags=re.MULTILINE)
        
        # 移除多余的空白行，但保留一个空行
        filtered_text = re.sub(r'\n\s*\n', '\n\n', filtered_text)
        # 移除开头和结尾的空白字符
        filtered_text = filtered_text.strip()
        
        # 移除控制字符（除了常见的空白字符）
        filtered_text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', filtered_text)
        
        return filtered_text
    
    def get_response(self, prompt):
        """
        向LLM发送请求并获取回复
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # 在提示中明确要求不使用表情符号
        full_prompt = f"{prompt}\n\n请用纯文字回复，不要使用任何表情符号、特殊符号或格式化标记，但可以使用正常的标点符号。"
        
        data = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": full_prompt}
            ]
        }
        
        try:
            response = httpx.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=30.0
            )
            response.raise_for_status()
            
            result = response.json()
            raw_response = result["choices"][0]["message"]["content"]
            
            # 过滤回复内容
            filtered_response = self.filter_response(raw_response)
            return filtered_response
        except Exception as e:
            print(f"LLM请求错误: {e}")
            return "抱歉，我无法处理您的请求。"

# 测试代码
if __name__ == "__main__":
    # 测试代码可以在这里添加
    pass