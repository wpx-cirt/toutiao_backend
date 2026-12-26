#整合根据Token 查询用户,返回用户
from fastapi import Header, HTTPException
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.db_conf import get_db
from crud import users


async def get_user_by_token(authorization:str=Header(...,alias="Authorization"),
                            db:AsyncSession=Depends(get_db)):
    #Bearer *****
    #token=authorization.split(" ")[1]
    token=authorization.replace("Bearer ", "")
    user=await users.validate_token(db,token)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="无效的令牌或者已经过期")
    return user
