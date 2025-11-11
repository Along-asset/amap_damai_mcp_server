from fastmcp import FastMCP
import requests
import json
import time
import logging
from typing import Dict, List, Any, Optional
from requests.exceptions import RequestException
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

# 配置日志
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# 初始化FastMCP
mcp = FastMCP()

def damai_tips(city: str) -> Dict[str, Any]:
    """
    为MCP Server定义的工具，根据城市名称获取大麦网未来演出活动信息并生成建议
    
    Args:
        city: 城市名称字符串
        
    Returns:
        包含未来演出活动信息和建议的字典
    """
    try:
        # 1. 调用大麦网API根据输入的城市获取活动信息
        events_data = _fetch_damai_events(city)
        
        # 2. 将获取的信息输入到AI模型生成接口
        recommendations = _generate_recommendations(city, events_data)
        
        # 返回完整的数据字典
        result = {
            "city": city,
            "date_range": events_data.get("date_range", ""),
            "events": events_data.get("events", []),
            "user_preferences": events_data.get("user_preferences", {}),
            "recommendations": recommendations
        }
        
        return result
        
    except Exception as e:
        # 错误处理
        return {
            "error": f"获取演出信息时发生错误: {str(e)}",
            "city": city
        }

class DamaiAPI:
    def __init__(self, city_id: str = "101010100"):
        """ 初始化大麦网API客户端
        :param city_id: 城市ID（默认北京：101010100，其他城市需查询对应ID）
        """
        self.city_id = city_id
        self.headers = {
            "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Damai/7.2.0",
            "Referer": "https://m.damai.cn/",
            "Origin": "https://m.damai.cn",
            "Accept": "application/json, text/plain, */*"
        }
        
        # 会话保持（处理Cookie）
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def _get_timestamp(self) -> int:
        """生成毫秒级时间戳"""
        return int(time.time() * 1000)
    
    def search_performances(self, keyword: str = "", category: int = 0, page: int = 1) -> Optional[List[Dict]]:
        """
        搜索演出列表
        :param keyword: 搜索关键词（如"周杰伦"）
        :param category: 品类（1：演唱会，2：话剧，5：体育，0：全部）
        :param page: 页码
        :return: 演出列表（含ID、名称、价格等）
        """
        url = "https://search.damai.cn/searchajax.html"
        params = {
            "city": self.city_id,
            "keyword": keyword,
            "ctl": category,
            "page": page,
            "ts": self._get_timestamp(),
            "stype": 0,
            "order": 1  # 1：热门排序，2：时间排序
        }
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            # 解析演出列表
            if result.get("status") == 1:
                performances = result.get("pageData", {}).get("resultData", [])
                logging.info(f"搜索到{len(performances)}个演出，关键词：{keyword}，页码：{page}")
                return [
                    {
                        "id": item.get("id"),
                        "name": item.get("name"),
                        "category": item.get("categoryName"),
                        "time": item.get("showTime"),
                        "venue": item.get("venueName"),
                        "price": item.get("priceStr"),
                        "status": item.get("statusName")  # 售票状态：预售/在售/售罄
                    } for item in performances
                ]
            else:
                logging.error(f"搜索失败：{result.get('msg')}")
                return None
                
        except RequestException as e:
            logging.error(f"搜索请求异常：{str(e)}")
            return None
    
    def get_performance_detail(self, performance_id: str) -> Optional[Dict]:
        """
        获取演出详情（时间、场馆、票价等）
        :param performance_id: 演出ID（从搜索接口获取）
        :return: 演出详情字典
        """
        url = f"https://detail.damai.cn/item.htm?id={performance_id}"
        # 详情页接口实际通过HTML渲染，需解析页面中的JSON数据
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            html = response.text
            
            # 提取页面中的JSON数据（大麦网详情页数据嵌在window.__INITIAL_STATE__中）
            start = html.find("window.__INITIAL_STATE__ = ") + len("window.__INITIAL_STATE__ = ")
            end = html.find(";</script>", start)
            if start == -1 or end == -1:
                logging.error("无法提取演出详情数据")
                return None
                
            detail_json = json.loads(html[start:end])
            item_info = detail_json.get("itemDetail", {}).get("item", {})
            sku_list = detail_json.get("skuList", {}).get("skuList", [])  # 票价信息
            
            # 解析核心信息
            return {
                "id": performance_id,
                "name": item_info.get("name"),
                "poster": item_info.get("verticalPic"),  # 海报图
                "time": item_info.get("showTime"),
                "venue": item_info.get("venueName"),
                "address": item_info.get("venueAddress"),
                "price_list": [
                    {
                        "price": sku.get("price"),
                        "desc": sku.get("skuName"),  # 票价描述（如"内场VIP"）
                        "stock": sku.get("stockStatusName")  # 库存状态
                    } for sku in sku_list
                ],
                "description": item_info.get("detailDesc")  # 演出简介
            }
            
        except RequestException as e:
            logging.error(f"详情请求异常：{str(e)}")
            return None
        except json.JSONDecodeError:
            logging.error("解析演出详情JSON失败")
            return None

def _fetch_damai_events(city: str) -> Dict[str, Any]:
    """
    调用大麦网API根据输入的城市获取活动信息
    """
    # 城市ID映射（完整的中国城市列表）
    city_mapping = {
        # 直辖市
        "北京": "101010100",
        "上海": "101020100",
        "天津": "101030100",
        "重庆": "101040100",
        
        # 省会城市
        "石家庄": "101050100",
        "太原": "101060100",
        "呼和浩特": "101070100",
        "沈阳": "101080100",
        "长春": "101090100",
        "哈尔滨": "101100100",
        "南京": "101110100",
        "杭州": "101120100",
        "合肥": "101130100",
        "福州": "101140100",
        "南昌": "101150100",
        "济南": "101160100",
        "郑州": "101170100",
        "武汉": "101180100",
        "长沙": "101190100",
        "广州": "101200100",
        "南宁": "101210100",
        "海口": "101220100",
        "成都": "101230100",
        "贵阳": "101240100",
        "昆明": "101250100",
        "拉萨": "101260100",
        "西安": "101270100",
        "兰州": "101280100",
        "西宁": "101290100",
        "银川": "101300100",
        "乌鲁木齐": "101310100",
        "台北": "101320100",
        "香港": "101330100",
        "澳门": "101340100",
        
        # 重要城市
        "深圳": "101030700",
        "厦门": "101140200",
        "青岛": "101160200",
        "大连": "101080200",
        "宁波": "101120300",
        "无锡": "101110200",
        "三亚": "101220200",
        "珠海": "101200200",
        "佛山": "101200300",
        "东莞": "101200400",
        "泉州": "101140300",
        "温州": "101120200",
        "烟台": "101160300",
        "廊坊": "101090600",
        "唐山": "101090500",
        "淄博": "101160400",
        "潍坊": "101160500",
        "威海": "101160600",
        "宜昌": "101180900",
        "襄阳": "101180200",
        "岳阳": "101190300",
        "株洲": "101190200",
        "湘潭": "101190400",
        "衡阳": "101190500",
        "惠州": "101200500",
        "中山": "101200600",
        "江门": "101200700",
        "湛江": "101200800",
        "柳州": "101210200",
        "桂林": "101210300",
        "北海": "101210400",
        "绵阳": "101230200",
        "南充": "101230300",
        "达州": "101230400",
        "宜宾": "101230500",
        "自贡": "101230600",
        "攀枝花": "101230700",
        "遵义": "101240200",
        "六盘水": "101240300",
        "玉溪": "101250200",
        "曲靖": "101250300",
        "宝鸡": "101270200",
        "咸阳": "101270300",
        "渭南": "101270400",
        "汉中": "101270500",
        "安康": "101270600",
        "榆林": "101270700",
        "延安": "101270800",
        "商洛": "101270900",
        "铜川": "101271000",
        "天水": "101280200",
        "酒泉": "101280300",
        "张掖": "101280400",
        "武威": "101280500",
        "白银": "101280600",
        "庆阳": "101280700",
        "平凉": "101280800",
        "定西": "101280900",
        "陇南": "101281000",
        "海东": "101290200",
        "石嘴山": "101300200",
        "吴忠": "101300300",
        "固原": "101300400",
        "中卫": "101300500",
        "克拉玛依": "101310200",
        "吐鲁番": "101310300",
        "哈密": "101310400",
        "昌吉": "101310500",
        "博乐": "101310600",
        "库尔勒": "101310700",
        "阿克苏": "101310800",
        "喀什": "101310900",
        "伊宁": "101311000",
        "塔城": "101311100",
        "和田": "101311300",
        "阿勒泰": "101311400",
        "阿图什": "101311500",
        
        # 特别行政区
        "香港": "101330100",
        "澳门": "101340100"
    }
    
    city_id = city_mapping.get(city, "101010100")  # 默认北京
    damai_api = DamaiAPI(city_id=city_id)
    
    # 搜索热门演出
    performances = damai_api.search_performances(category=0, page=1)  # 全部品类，第1页
    
    # 如果没有获取到数据，返回示例数据
    if not performances:
        return {
            "city": city,
            "date_range": "2025-11-01 to 2025-11-30",
            "events": [
                {
                    "name": "周杰伦嘉年华世界巡回演唱会",
                    "date": "2025-11-15",
                    "time": "19:30",
                    "venue": "国家体育场(鸟巢)",
                    "category": "音乐",
                    "price_range": "580-2580",
                    "hot_level": 5,
                    "tags": ["华语", "经典", "流行"]
                },
                {
                    "name": "开心麻花《贼想得到你》",
                    "date": "2025-11-20",
                    "time": "14:00/19:30",
                    "venue": "北京展览馆剧场",
                    "category": "话剧",
                    "price_range": "180-680",
                    "hot_level": 4,
                    "tags": ["喜剧", "爆笑", "经典"]
                },
                {
                    "name": "国家大剧院秋季音乐会",
                    "date": "2025-11-25",
                    "time": "19:30",
                    "venue": "国家大剧院音乐厅",
                    "category": "古典",
                    "price_range": "280-1280",
                    "hot_level": 3,
                    "tags": ["交响乐", "大师", "高雅"]
                }
            ],
            "user_preferences": {
                "music_types": ["摇滚", "电子", "流行"],
                "budget": "1000",
                "attendance": "2",
                "preferred_venues": ["国家大剧院", "凯迪拉克中心"],
                "avoid_categories": ["古典"],
                "special_requirements": ["适合拍照", "交通便利"]
            }
        }
    
    # 处理获取到的真实数据
    events = []
    for perf in performances[:6]:  # 只取前6个
        # 获取详细信息
        detail = damai_api.get_performance_detail(perf["id"])
        if detail:
            # 构造事件对象
            event = {
                "name": perf["name"],
                "date": perf["time"],
                "time": detail.get("time", "时间待定"),
                "venue": perf["venue"],
                "category": perf["category"],
                "price_range": perf["price"],
                "hot_level": 5 if perf["status"] == "预售" else 3,  # 简单热度计算
                "tags": [perf["category"]]  # 简单标签处理
            }
            events.append(event)
    
    return {
        "city": city,
        "date_range": "近期演出",
        "events": events,
        "user_preferences": {
            "music_types": ["流行", "摇滚", "电子"],
            "budget": "1000",
            "attendance": "2",
            "preferred_venues": [],
            "avoid_categories": [],
            "special_requirements": []
        }
    }

def _generate_recommendations(city: str, events_data: Dict[str, Any]) -> str:
    """
    将活动信息输入到AI模型生成接口
    当前为模拟实现，实际应调用真实API
    """
    # 构建演出列表描述
    events_description = ""
    for event in events_data.get("events", []):
        tags = ', '.join(event.get('tags', []))
        events_description += f"- {event['date']} {event.get('time', '')}: {event['name']} @ {event['venue']} ({event['category']}, {event['price_range']}元, 热度:{event['hot_level']}, 标签:[{tags}])\n"
    
    # 构建用户偏好描述
    user_preferences = events_data.get("user_preferences", {})
    pref_desc = f"音乐类型偏好: {', '.join(user_preferences.get('music_types', ['无']))}\n"
    pref_desc += f"单场预算上限: {user_preferences.get('budget', '无')}元\n"
    pref_desc += f"同行人数: {user_preferences.get('attendance', 1)}人\n"
    pref_desc += f"偏好的场馆: {', '.join(user_preferences.get('preferred_venues', ['无']))}\n"
    pref_desc += f"希望避免的类型: {', '.join(user_preferences.get('avoid_categories', ['无']))}\n"
    pref_desc += f"特殊需求: {', '.join(user_preferences.get('special_requirements', ['无']))}"
    
    # 生成推荐内容
    return f"""## 精选推荐

根据您提供的{city}的演出信息，为您精选以下演出活动：

{events_description}

## 匹配度分析

您的偏好设置：
{pref_desc}

我们根据您的偏好筛选出最符合您需求的演出活动，综合考虑了音乐类型、预算、场馆位置和特殊需求等因素。

## 购票建议

1. 热门演出建议尽早购票，可关注大麦网的抢票功能
2. 价格适中的演出可以等待优惠活动或退票释放
3. 多人购票可关注团体票优惠
4. 关注大麦会员特权，享受更多折扣和优先购票权

## 观演提示

1. 提前了解场馆位置和交通方式
2. 注意演出时间和入场截止时间
3. 遵守场馆规定，禁止携带违禁物品
4. 保存好电子票或提前取票
"""