

from fastapi import FastAPI, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import jwt
import datetime
import uvicorn

# 导入你本地的模块
from models import QueryRequest
from rag_engine import init_vector_db, ask_llm_stream
from database import get_user_by_username, create_user
from passlib.context import CryptContext

app = FastAPI(title="智能图书问答系统")

# 允许跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载前端静态文件夹
app.mount("/static", StaticFiles(directory="static"), name="static")


# 启动时初始化知识库
@app.on_event("startup")
async def startup_event():
    init_vector_db()


# ================= 登录注册鉴权系统 =================

SECRET_KEY = "my_super_secret_key"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# 定义接收的账号密码格式
class UserAuth(BaseModel):
    username: str
    password: str


# 1. 注册接口
@app.post("/api/register")
def register(user: UserAuth):
    if get_user_by_username(user.username):
        raise HTTPException(status_code=400, detail="用户名已存在")
    if create_user(user.username, user.password):
        return {"code": 200, "message": "注册成功"}
    raise HTTPException(status_code=500, detail="注册失败")


# 2. 登录接口
@app.post("/api/login")
def login(user: UserAuth):
    db_user = get_user_by_username(user.username)
    # 校验用户名和加密后的密码是否匹配
    if not db_user or not pwd_context.verify(user.password, db_user['password']):
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    # 登录成功，生成 Token (有效期2小时)
    token = jwt.encode({"user": user.username, "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2)},
                       SECRET_KEY, algorithm="HS256")
    return {"code": 200, "token": token}


# 3. 写个“门禁”校验器（查请求头里的 Token）
def verify_token(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="请先登录")
    token = authorization.split(" ")[1]
    try:
        jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except:
        raise HTTPException(status_code=401, detail="登录已过期，请重新登录")


# ================= 核心问答接口 =================

# 4. 给问答接口加上门禁（user=Depends(verify_token)）
@app.post("/api/ask")
async def ask_question(req: QueryRequest, user=Depends(verify_token)):
    # 注意：这里的 user 参数其实拿到了 Token 里的字典信息，我们可以打印出来看看是谁在提问
    print(f"🔥 收到已登录用户的请求！")
    return StreamingResponse(ask_llm_stream(req.question), media_type="text/event-stream")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)