"""
FAQ检索系统主入口
整合所有模块，提供完整的系统运行能力
"""

import logging

import uvicorn

from config import config


def run_api_server():
    """运行API服务器"""
    logger = logging.getLogger(__name__)
    logger.info("启动FAQ检索系统API服务器...")

    from api import app

    uvicorn.run(
        app,
        host=config.Api.host,
        port=config.Api.port,
        reload=config.Api.debug
    )


def main():
    """主函数"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    run_api_server()


if __name__ == "__main__":
    main()
