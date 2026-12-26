from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class UserRequest(BaseModel):
    username:str
    password:str

# user_info 对应的类：基础类 + Info 类（id、用户名）
# usage
class UserInfoBase(BaseModel):
    """
    用户信息基础数据模型
    """
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    avatar: Optional[str] = Field(None, max_length=255, description="头像URL")
    gender: Optional[str] = Field(None, max_length=10, description="性别")
    bio: Optional[str] = Field(None, max_length=500, description="个人简介")

#继承UserInfoBase类,让用户拥有昵称、头像、性别、简介等信息
class UserInfoResponse(UserInfoBase):
    id: int
    username: str

    #有时候没有token,直接走这个模型,有token就走下面的模型
    # 模型类配置
    model_config = ConfigDict(
        from_attributes=True  # 允许从 ORM 对象属性中取值
    )


# data 数据类型
class UserAuthResponse(BaseModel):
    token: str
    user_info: UserInfoResponse = Field(..., alias="userInfo")

    # 模型类配置
    model_config = ConfigDict(
        populate_by_name=True,  # alias / 字段名兼容
        from_attributes=True    # 允许从 ORM 对象属性中取值
    )

#更新用户信息
# 更新用户信息的模型类
class UserUpdateRequest(BaseModel):
    nickname: str = None
    avatar: str = None
    gender: str = None
    bio: str = None
    phone: str = None

#更新用户密码
class UserUpdatePasswordRequest(BaseModel):
    old_password: str = Field(...,alias="oldPassword")
    new_password: str = Field(...,alias="newPassword")
