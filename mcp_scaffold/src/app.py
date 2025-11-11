from fastmcp import FastMCP
from src.tools import calculator
from src.tools import damai_tips
from src.resources import info


# 初始化MCP服务器实例
mcp = FastMCP("MCP Scaffold")


# 注册计算工具
@mcp.tool
def add(a: int, b: int) -> int:
    """将两个整数相加"""
    return calculator.add(a, b)


@mcp.tool
def subtract(a: int, b: int) -> int:
    """从第一个数中减去第二个数"""
    return calculator.subtract(a, b)


@mcp.tool
def multiply(a: int, b: int) -> int:
    """将两个整数相乘"""
    return calculator.multiply(a, b)


@mcp.tool
def divide(a: int, b: int) -> float:
    """将第一个数除以第二个数"""
    return calculator.divide(a, b)


@mcp.tool
def hello_world(name: str = "World") -> str:
    """返回问候语"""
    return f"Hello, {name}!"


# 注册票务工具
@mcp.tool
def get_damai_tips(city: str) -> dict:
    """根据城市获取大麦网演出推荐"""
    return damai_tips.damai_tips(city)

# 注册资源
@mcp.resource("info/server")
def get_server_info() -> dict:
    """获取服务器信息"""
    return info.get_server_info()


@mcp.resource("info/tools")
def get_available_tools() -> list:
    """获取可用工具列表"""
    return info.get_available_tools()


if __name__ == "__main__":
    # 运行MCP服务器
    mcp.run(host="127.0.0.1", port=8000)