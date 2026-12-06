import pymysql
from config import DB_CONFIG
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_all_books():
    """去 MySQL 里把所有书搬出来"""
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor(pymysql.cursors.DictCursor) # 返回字典格式
        cursor.execute("SELECT id, title, author, description FROM books")
        result = cursor.fetchall()
        return result
    except Exception as e:
        print(f"数据库连接失败: {e}")
        return []
    finally:
        if 'conn' in locals() and conn.open:
            cursor.close()
            conn.close()


def get_user_by_username(username: str):
    """根据用户名查用户"""
    conn = pymysql.connect(**DB_CONFIG)
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
    user = cursor.fetchone()
    conn.close()
    return user

def create_user(username: str, password: str):
    """注册新用户（密码加密后存入）"""
    hashed_password = pwd_context.hash(password) # 🌟 密码加密
    conn = pymysql.connect(**DB_CONFIG)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (username, hashed_password)
        )
        conn.commit()
        return True
    except Exception as e:
        print(f"注册失败: {e}")
        return False
    finally:
        conn.close()