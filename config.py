import os
from dotenv import load_dotenv

# 加载 .env 文件里的密码和 Key
load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": os.getenv("DB_PASSWORD"),
    "database": "book_qa",
    "charset": "utf8mb4"
}