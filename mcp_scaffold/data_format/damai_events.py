import json
import os

# 获取当前文件所在目录
current_dir = os.path.dirname(os.path.abspath(__file__))
# 构建JSON文件路径
json_file_path = os.path.join(current_dir, 'damai_events.json')

# 读取JSON数据
with open(json_file_path, 'r', encoding='utf-8') as f:
    data = json.load(f)