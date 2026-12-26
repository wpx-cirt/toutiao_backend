#根据用户名去查询用户from sqlalchemy import select
import uuid
from datetime import datetime, timedelta

from fastapi import Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from models.users import User, UserToken
from schemas.users import UserRequest, UserUpdateRequest
from utils import security

#根据用户名去查询用户
async def get_user_by_username(db:AsyncSession,username:str):
    stmt=select(User).where(User.username==username)
    result=await db.execute(stmt)
    return result.scalar_one_or_none()

#创建用户
async def create_user(db:AsyncSession,user:UserRequest):
    #对密码进行加密
    hash_password=security.get_hash_password(user.password)
    user=User(username=user.username,password=hash_password)
    db.add(user)
    await db.commit()
    #刷新用户数据
    await db.refresh(user)
    return  user

#生成token
async def generate_token(db:AsyncSession,user_id:int):
    #创建token
    token=str(uuid.uuid4())
    #创建过期时间
    expires_at=datetime.now()+timedelta(days=7)
    query=select(UserToken).where(UserToken.user_id==user_id)
    result=await db.execute(query)
    usertoken=result.scalar_one_or_none()
    if usertoken:
        usertoken.token=token
        usertoken.expires_at=expires_at
    else:
        usertoken=UserToken(user_id=user_id,token=token,expires_at=expires_at)
        db.add(usertoken)
        await db.commit()
    return token


#验证用户
async def authenticate_user(db:AsyncSession,username:str,password:str):
    user=await get_user_by_username(db,username)
    if not user:
        return None
    if not security.verify_password(password,user.password):
        return None
    return user

#验证token
async def validate_token(db:AsyncSession,token:str):
    query=select(UserToken).where(UserToken.token==token)
    result=await db.execute(query)
    usertoken=result.scalar_one_or_none()
    if not usertoken or usertoken.expires_at<datetime.now():
        return None
    query=select( User).where(User.id==usertoken.user_id)
    result=await db.execute(query)
    return result.scalar_one_or_none()

#更新用户信息
async def update_user_info(user_data:UserUpdateRequest,db:AsyncSession,username:str):
    #update(User).where(User.username==username).values(字段=值,字段=值)
    #user_data是一个pydanitic类型,得到字典--->**解包
    #没有设置值的不更新
    #user_data.model_dump(),就是将pydantic类型转换成字典
    #exclude_unset=True,排除未设置值的字段
    #exclude_none= True,排除值为None的字段
    query=update(User).where(User.username==username).values(**user_data.model_dump(
        exclude_unset=True,
        exclude_none= True
    ))
    result=await db.execute(query)
    await db.commit()

    # #检查更新
    # if result.rowcount==0:
    #     raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="用户不存在")

    #获取一下更新的用户
    update_user=await get_user_by_username(db,username)
    return update_user

#更新用户密码
async def update_user_password(db:AsyncSession,username:str,old_password:str,new_password:str):
    user=await get_user_by_username(db,username)
    if not security.verify_password(old_password,user.password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="旧密码错误")
    hash_password=security.get_hash_password(new_password)
    query=update(User).where(User.username==username).values(password=hash_password)
    await db.execute(query)
    await db.commit()
    return user