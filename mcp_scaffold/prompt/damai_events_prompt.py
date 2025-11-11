def generate_prompt(city: str, events: list, user_preferences: dict) -> str:
    """
    生成用于AI模型的提示词，根据大麦演出数据和用户偏好生成未来30天活动建议
    
    Args:
        city: 城市名称
        events: 演出活动列表，包含名称、时间、地点等信息
        user_preferences: 用户偏好，包括音乐类型、预算等
    
    Returns:
        格式化的提示词字符串
    """
    # 构建演出列表描述
    events_description = ""
    for event in events:
        tags = ', '.join(event.get('tags', []))
        events_description += f"- {event['date']} {event['time']}: {event['name']} @ {event['venue']} ({event['category']}, {event['price_range']}元, 热度:{event['hot_level']}, 标签:[{tags}])\n"
    
    # 构建用户偏好描述
    pref_desc = f"音乐类型偏好: {', '.join(user_preferences.get('music_types', ['无']))}\n"
    pref_desc += f"单场预算上限: {user_preferences.get('budget', '无')}元\n"
    pref_desc += f"同行人数: {user_preferences.get('attendance', 1)}人\n"
    pref_desc += f"偏好的场馆: {', '.join(user_preferences.get('preferred_venues', ['无']))}\n"
    pref_desc += f"希望避免的类型: {', '.join(user_preferences.get('avoid_categories', ['无']))}\n"
    pref_desc += f"特殊需求: {', '.join(user_preferences.get('special_requirements', ['无']))}"
    
    prompt = f"""## 角色
你是一位专业的演出活动策划顾问，擅长根据用户的兴趣和预算推荐合适的文化娱乐活动。

## 背景
以下是{city}未来30天内即将举行的热门演出活动信息：
{events_description}

## 用户偏好
{pref_desc}

## 任务
请为用户生成一份《未来30天{city}演出活动参加建议》，要求：

1. 从活动列表中筛选并推荐3-5个最符合用户偏好的演出活动
2. 对每个推荐活动详细说明推荐理由，包括：
   - 与用户音乐类型偏好的匹配度
   - 价格是否在预算范围内
   - 场馆是否符合用户偏好
   - 是否满足用户的特殊需求
   - 活动热度和口碑评价
3. 提供购票建议，包括：
   - 是否有早鸟票或优惠信息
   - 推荐座位区域
   - 购票渠道和注意事项
4. 给出交通和观演温馨提示，包括：
   - 最佳出行方式
   - 周边餐饮推荐
   - 观演须知和禁忌
5. 语言风格亲切专业，避免过度营销

## 输出格式
采用Markdown格式，包含以下部分：
# 未来30天{city}演出活动参加建议

## 🎯 精选推荐
(列出推荐的3-5个活动，每个活动包含推荐理由)

## 🎫 购票指南
(提供购票建议)

## 🚇 观演提示
(提供交通和观演温馨提示)

## ⭐ 总结
(简要总结推荐亮点)
"""
    
    return prompt