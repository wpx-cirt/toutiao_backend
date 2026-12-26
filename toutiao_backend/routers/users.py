

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from models.users import User
from schemas.users import UserRequest, UserAuthResponse, UserInfoResponse, UserUpdateRequest, UserUpdatePasswordRequest
from config.db_conf import get_db
from  crud import users
from utils.response import success_response
from utils.auth import get_user_by_token


router=APIRouter(prefix="/api/user",tags=["users"])

#用户注册
@router.post("/register")
async def register(user_data:UserRequest,db:AsyncSession=Depends(get_db)):
    #注册逻辑:验证用户是否存在->创建用户->生成token->响应结果
    existing_user=await users.get_user_by_username(db,user_data.username)
    #验证用户是否存在
    if existing_user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="用户已存在")
    #创建用户
    new_user=await users.create_user(db,user_data)

    #生成token
    token=await users.generate_token(db,new_user.id)

    #多行注释,ctrl+/
    #
    # return {
    #     "code": 200,
    #     "message": "注册成功",
    #     "data": {
    #         "token": token,
    #         "userInfo": {
    #             "id": new_user.id,
    #             "username": new_user.username,
    #             "bio": new_user.bio,
    #             "avatar": new_user.avatar
    #         }
    #     }
    # }


    #其中的UserInfoResponse.model_validate(new_user),与schemas中定义的模型类 from_attributes=True 有关
    """
    UserAuthResponse(
    token="你的token字符串",
    userInfo=UserInfoResponse(
        id=xxx,
        username="xxx",
        email="xxx",
        # 其他你定义的用户字段
    )
    )
    response_data的数据是这样的,是个pydtic类型
    """
    response_data=UserAuthResponse(token=token,userInfo=UserInfoResponse.model_validate(new_user))
    return success_response(message="注册成功",data=response_data)
"""
{
  "code": 200,
  "message": "注册成功",
  "data": {
    "token": "eyJhbGciOiJIUzI1...",
    "userInfo": {
      "id": 1,
      "username": "test",
      "email": "test@qq.com"
    }
  }
}
"""

#用户登录
@router.post("/login")
async def login(user_data:UserRequest,db:AsyncSession=Depends(get_db)):
    #登录逻辑:验证用户是否存在->验证密码->生成token->响应结果
    user=await users.authenticate_user(db,user_data.username,user_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="用户名或密码错误")
    token=await users.generate_token(db,user.id)
    response_data=UserAuthResponse(token=token,userInfo=UserInfoResponse.model_validate(user))
    return success_response(message="登录成功",data=response_data)

#获取用户信息
#查token查用户--->封装crud--->工具整合成一个工具函数--->路由导入使用:通过依赖注入
@router.get("/info")
async def get_user_info(user:User=Depends(get_user_by_token)):
    return success_response(message="登录成功",data=UserInfoResponse.model_validate(user))

#更新用户信息
@router.put("/update")
async def update_user_info(user_data:UserUpdateRequest,user:User=Depends(get_user_by_token),db:AsyncSession=Depends(get_db)):
    user=await users.update_user_info(user_data,db,user.username)
    return success_response(message="更新成功",data=UserInfoResponse.model_validate(user))

#更新用户密码
@router.put("/password")
async def update_user_password(user_data:UserUpdatePasswordRequest,user:User=Depends(get_user_by_token),db:AsyncSession=Depends(get_db)):
    user=await users.update_user_password(db,user.username,user_data.old_password,user_data.new_password)
    return success_response(message="更新成功",data=UserInfoResponse.model_validate(user))