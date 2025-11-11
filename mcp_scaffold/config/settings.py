import os
from typing import Optional


class Settings:
    """
    MCP Server配置设置
    """
    
    # 服务器配置
    HOST: str = os.getenv("HOST", "127.0.0.1")
    PORT: int = int(os.getenv("PORT", 8000))
    DEBUG: bool = bool(os.getenv("DEBUG", True))
    
    # 应用配置
    APP_NAME: str = "MCP Server Scaffold"
    VERSION: str = "1.0.0"
    
    # 安全配置
    SECRET_KEY: Optional[str] = os.getenv("SECRET_KEY")
    
    # 日志配置
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()