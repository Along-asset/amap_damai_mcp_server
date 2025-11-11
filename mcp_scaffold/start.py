#!/usr/bin/env python3
"""
MCP Server 启动脚本
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.app import mcp
from config.settings import settings

if __name__ == "__main__":
    # 从配置中获取host和port，也可通过命令行参数指定
    host = settings.HOST
    port = settings.PORT
    
    # 如果提供了命令行参数，则使用它们
    if len(sys.argv) > 1:
        host = sys.argv[1]
    if len(sys.argv) > 2:
        port = int(sys.argv[2])
    
    print(f"Starting MCP Server on {host}:{port}")
    print(f"Access MCP endpoint at http://{host}:{port}/mcp")
    
    # 运行MCP服务器
    mcp.run(host=host, port=port)