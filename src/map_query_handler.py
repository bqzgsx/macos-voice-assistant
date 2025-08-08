# map_query_handler.py
import re
from src.gaode_api_handler import GaodeAPIHandler

class MapQueryHandler:
    def __init__(self):
        self.gaode_handler = GaodeAPIHandler()
        
    def is_map_query(self, query):
        """
        判断是否为地图相关查询
        """
        map_keywords = [
            '天气', '气温', '温度', '预报',
            '路线', '怎么去', '怎么走', '导航', '路径',
            '附近', '查找', '搜索', '哪里',
            '距离', '多远', '多长时间'
        ]
        
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in map_keywords)
        
    def process_map_query(self, query):
        """
        处理地图相关查询
        """
        try:
            return self.gaode_handler.process_query(query)
        except Exception as e:
            return f"地图查询处理出错: {str(e)}"
            
    def extract_and_process(self, text):
        """
        从文本中提取并处理地图查询
        """
        # 检查是否包含地图查询关键字
        if self.is_map_query(text):
            # 处理地图查询
            return self.process_map_query(text)
        else:
            # 不是地图查询，返回None表示不需要特殊处理
            return None

# 测试代码
if __name__ == "__main__":
    # 测试代码可以在这里添加
    pass