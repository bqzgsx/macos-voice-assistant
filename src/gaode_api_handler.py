# gaode_api_handler.py
import requests
import os
from urllib.parse import urlencode

class GaodeAPIHandler:
    def __init__(self):
        # 从环境变量获取API密钥
        self.api_key = os.getenv("GAODE_API_KEY", "e666d933580f810a6c3be624c6b8167c")
        
    def get_weather(self, city):
        """
        获取天气信息
        """
        try:
            url = "https://restapi.amap.com/v3/weather/weatherInfo"
            params = {
                'key': self.api_key,
                'city': city,
                'extensions': 'all',  # 获取预报天气
                'output': 'JSON'
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get('status') == '1':
                # 解析天气数据
                weather_info = ""
                if 'forecasts' in data and data['forecasts']:
                    forecast = data['forecasts'][0]
                    weather_info += f"{forecast['city']}天气预报:\n"
                    for cast in forecast['casts']:
                        weather_info += f"{cast['date']} {cast['week']} {cast['dayweather']} {cast['nightweather']} "
                        weather_info += f"温度:{cast['nighttemp']}-{cast['daytemp']}℃ "
                        weather_info += f"风向:{cast['daywind']} 风力:{cast['daypower']}级\n"
                elif 'lives' in data and data['lives']:
                    live = data['lives'][0]
                    weather_info += f"{live['city']}当前天气:\n"
                    weather_info += f"天气:{live['weather']} 温度:{live['temperature']}℃ "
                    weather_info += f"湿度:{live['humidity']}% 风向:{live['winddirection']} 风力:{live['windpower']}级\n"
                    weather_info += f"更新时间:{live['reporttime']}"
                    
                return weather_info
            else:
                return f"获取天气信息失败: {data.get('info', '未知错误')}"
                
        except Exception as e:
            return f"天气查询出错: {str(e)}"
            
    def get_geocode(self, address):
        """
        地理编码：将地址转换为经纬度
        """
        try:
            url = "https://restapi.amap.com/v3/geocode/geo"
            params = {
                'key': self.api_key,
                'address': address,
                'output': 'JSON'
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get('status') == '1' and data.get('geocodes'):
                geocode = data['geocodes'][0]
                location = geocode['location']
                return location, geocode['formatted_address']
            else:
                return None, f"地理编码失败: {data.get('info', '未知错误')}"
                
        except Exception as e:
            return None, f"地理编码出错: {str(e)}"
            
    def get_route(self, origin, destination, strategy=0):
        """
        路径规划
        strategy: 0-速度最快, 1-避免收费, 2-距离最短
        """
        try:
            # 先获取起点和终点的地理编码
            origin_location, origin_addr = self.get_geocode(origin)
            if not origin_location:
                return origin_addr  # 返回错误信息
                
            dest_location, dest_addr = self.get_geocode(destination)
            if not dest_location:
                return dest_addr  # 返回错误信息
            
            url = "https://restapi.amap.com/v3/direction/driving"
            params = {
                'key': self.api_key,
                'origin': origin_location,
                'destination': dest_location,
                'strategy': strategy,
                'output': 'JSON'
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get('status') == '1' and data.get('route'):
                route = data['route']
                if 'paths' in route and route['paths']:
                    path = route['paths'][0]
                    route_info = f"从 {origin_addr} 到 {dest_addr} 的路线规划:\n"
                    route_info += f"总距离: {int(path['distance'])/1000:.1f}公里\n"
                    route_info += f"预计时间: {int(path['duration'])/60:.0f}分钟\n"
                    
                    if 'steps' in path:
                        route_info += "路线详情:\n"
                        for i, step in enumerate(path['steps'][:5], 1):  # 只显示前5步
                            route_info += f"{i}. {step['instruction']}\n"
                            
                    if len(path['steps']) > 5:
                        route_info += "... (更多路线详情请使用高德地图应用查看)\n"
                        
                    return route_info
                else:
                    return "未找到路线信息"
            else:
                return f"路线规划失败: {data.get('info', '未知错误')}"
                
        except Exception as e:
            return f"路线规划出错: {str(e)}"
            
    def search_place(self, keywords, city=None):
        """
        搜索地点
        """
        try:
            url = "https://restapi.amap.com/v3/place/text"
            params = {
                'key': self.api_key,
                'keywords': keywords,
                'output': 'JSON',
                'offset': 5,  # 只返回前5个结果
                'page': 1,
                'extensions': 'all'
            }
            
            if city:
                params['city'] = city
                
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if data.get('status') == '1' and data.get('pois'):
                places_info = f"搜索 '{keywords}' 的结果:\n"
                for i, poi in enumerate(data['pois'][:5], 1):
                    places_info += f"{i}. {poi['name']}\n"
                    places_info += f"   地址: {poi.get('address', '无地址信息')}\n"
                    if poi.get('tel'):
                        places_info += f"   电话: {poi['tel']}\n"
                    places_info += f"   距离: {poi.get('distance', '未知')}米\n\n"
                    
                return places_info
            else:
                return f"地点搜索失败: {data.get('info', '未找到相关地点')}"
                
        except Exception as e:
            return f"地点搜索出错: {str(e)}"
            
    def extract_city_from_query(self, query):
        """
        从查询中提取城市名
        """
        # 预定义的城市列表（可以扩展）
        major_cities = [
            '北京', '上海', '广州', '深圳', '杭州', '南京', '成都', '武汉', '西安', '重庆',
            '天津', '苏州', '无锡', '常州', '扬州', '徐州', '连云港', '淮安', '盐城', '镇江',
            '泰州', '宿迁', '合肥', '芜湖', '蚌埠', '淮南', '马鞍山', '淮北', '铜陵', '安庆',
            '黄山', '阜阳', '宿州', '滁州', '六安', '宣城', '池州', '亳州', '福州', '厦门',
            '泉州', '南宁', '柳州', '桂林', '海口', '三亚', '石家庄', '保定', '张家口', '承德',
            '唐山', '廊坊', '沧州', '邯郸', '邢台', '济南', '青岛', '淄博', '枣庄', '东营',
            '烟台', '潍坊', '济宁', '泰安', '威海', '日照', '滨州', '德州', '聊城', '临沂',
            '菏泽', '郑州', '开封', '洛阳', '平顶山', '安阳', '鹤壁', '新乡', '焦作', '濮阳',
            '许昌', '漯河', '三门峡', '南阳', '商丘', '信阳', '周口', '驻马店', '太原', '大同',
            '阳泉', '长治', '晋城', '朔州', '晋中', '运城', '忻州', '临汾', '吕梁', '呼和浩特',
            '包头', '乌海', '赤峰', '通辽', '鄂尔多斯', '呼伦贝尔', '巴彦淖尔', '乌兰察布'
        ]
        
        # 首先检查预定义城市列表
        for city in major_cities:
            if city in query:
                return city
        
        # 如果没有匹配到预定义城市，尝试通过后缀识别
        # 查找常见城市后缀
        city_suffixes = ['市', '县', '区']
        for suffix in city_suffixes:
            if suffix in query:
                # 找到可能的城市名
                pos = query.find(suffix)
                if pos > 0:
                    # 提取前几个字符作为城市名
                    start = max(0, pos - 5)  # 最多回溯5个字符
                    potential_city = query[start:pos+1]
                    # 简单验证（确保长度合理）
                    if 2 <= len(potential_city) <= 10:
                        return potential_city
        
        # 默认返回北京
        return '北京'
    
    def process_query(self, query):
        """
        处理用户查询请求
        """
        original_query = query
        query = query.lower().strip()
        
        # 天气查询
        if any(keyword in query for keyword in ['天气', '气温', '温度', '预报']):
            # 提取城市名
            city = self.extract_city_from_query(original_query)
            return self.get_weather(city)
            
        # 路线规划
        elif any(keyword in query for keyword in ['路线', '怎么去', '导航', '路径']):
            # 简单的起点终点识别
            if '到' in query:
                parts = query.split('到')
                if len(parts) >= 2:
                    origin = parts[0].replace('从', '').strip()
                    destination = parts[1].strip()
                    return self.get_route(origin, destination)
                    
        # 地点搜索
        elif any(keyword in query for keyword in ['附近', '查找', '搜索', '哪里']):
            # 提取关键词
            keywords = query.replace('附近', '').replace('查找', '').replace('搜索', '').replace('哪里有', '').strip()
            if keywords:
                return self.search_place(keywords)
                
        # 如果无法识别查询类型
        return "抱歉，我不太明白您的查询请求。您可以询问天气、路线规划或地点搜索相关的问题。"

# 测试代码
if __name__ == "__main__":
    # 测试代码可以在这里添加
    pass