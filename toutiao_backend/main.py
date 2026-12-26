from fastapi import FastAPI
from routers import news, users,favorite,history
from fastapi.middleware.cors import  CORSMiddleware

from utils.exception_handler import register_exception_handlers

app = FastAPI()

#注册全局异常处理
register_exception_handlers( app)

# 允许的来源（可以是域名列表）
origins = [
    "http://localhost",
    "http://localhost:3000",
    "https://your-frontend-domain.com"
]

# 配置CORS,解决跨域问题
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许的源,开发阶段允许所有的源,测试阶段只允许指定源
    allow_credentials=True, #允许携带cookie
    allow_methods=["*"], #允许的请求方法
    allow_headers=["*"], #允许的请求头
)

@app.get("/")
async def root():
    return {"message": "Hello World"}

#挂载路由/注册路由
app.include_router(news.router)
app.include_router(users.router)
app.include_router(favorite.router)
app.include_router(history.router)


