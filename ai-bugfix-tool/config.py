"""
配置管理模块
从 .env 文件或环境变量读取配置
"""
import os
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

# 智谱AI 配置
ZHIPUAI_API_KEY = os.getenv("ZHIPUAI_API_KEY", "")
ZHIPUAI_BASE_URL = "https://open.bigmodel.cn/api/paas/v4"
ZHIPUAI_MODEL = os.getenv("ZHIPUAI_MODEL", "glm-4-flash")

# 应用路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLES_DIR = os.path.join(BASE_DIR, "samples")
DATA_DIR = os.path.join(BASE_DIR, "data")
RECORDS_FILE = os.path.join(DATA_DIR, "records.json")

# Flask 配置
SECRET_KEY = os.getenv("SECRET_KEY", "ai-bugfix-tool-2026")


def check_api_key():
    """检查 API Key 是否已配置"""
    return bool(ZHIPUAI_API_KEY and ZHIPUAI_API_KEY != "your_api_key_here")
