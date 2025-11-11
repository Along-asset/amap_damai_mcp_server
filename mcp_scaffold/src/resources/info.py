from datetime import datetime


def get_server_info() -> dict:
    """获取服务器信息"""
    return {
        "name": "MCP Server Scaffold",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }


def get_available_tools() -> list:
    """获取可用工具列表"""
    return [
        {
            "name": "calculator",
            "description": "Basic calculator operations",
            "functions": ["add", "subtract", "multiply", "divide"]
        },
        {
            "name": "hello_world",
            "description": "Simple greeting function"
        }
    ]