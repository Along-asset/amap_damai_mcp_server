# MCP Server Scaffold

基于FastMCP框架的MCP Server脚手架工程

## 项目结构

```
mcp_scaffold/
├── src/                 # 源代码目录
│   ├── __init__.py
│   ├── app.py           # 主应用文件
│   ├── tools/           # 工具模块
│   │   ├── __init__.py
│   │   └── calculator.py # 计算器工具示例
│   └── resources/       # 资源模块
│       ├── __init__.py
│       └── info.py      # 信息资源示例
├── config/              # 配置文件
│   └── settings.py      # 应用配置
├── tests/               # 测试文件
├── docs/                # 文档
├── requirements.txt     # 项目依赖
└── README.md           # 项目说明
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行服务器

```bash
python src/app.py
```

服务器将在 `http://127.0.0.1:8000` 上运行

## 使用方法

这是一个基于FastMCP框架的MCP Server脚手架，你可以:

1. 在 `src/tools/` 目录下添加自己的工具模块
2. 在 `src/resources/` 目录下添加资源定义
3. 在 `src/app.py` 中注册这些工具和资源

### 添加新工具示例

```python
# 在 src/tools/ 目录下创建新文件

# src/tools/my_tool.py
def my_function(param1: str, param2: int) -> str:
    """工具函数说明"""
    return f"处理结果: {param1} - {param2}"

# 在 src/app.py 中注册
from src.tools import my_tool

@mcp.tool
def my_function(param1: str, param2: int) -> str:
    """工具函数说明"""
    return my_tool.my_function(param1, param2)
```

### 添加新资源示例

```python
# 在 src/resources/ 目录下创建新文件

# src/resources/my_resource.py
def get_my_data() -> dict:
    """获取自定义数据"""
    return {"data": "my custom data"}

# 在 src/app.py 中注册
from src.resources import my_resource

@mcp.resource("my/data")
def get_my_data() -> dict:
    """获取自定义数据"""
    return my_resource.get_my_data()
```

## 访问MCP端点

默认情况下，MCP端点可通过以下URL访问:
- HTTP: `http://127.0.0.1:8000/mcp`
- SSE: `http://127.0.0.1:8000/mcp/sse`

## 配置

在 `config/settings.py` 中可以修改服务器配置，也可以通过环境变量覆盖:
- `HOST`: 服务器主机地址 (默认: 127.0.0.1)
- `PORT`: 服务器端口 (默认: 8000)
- `DEBUG`: 调试模式 (默认: True)