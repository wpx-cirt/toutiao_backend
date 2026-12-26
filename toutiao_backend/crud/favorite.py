#检查,用户是否收藏了新闻
from fastapi import HTTPException
from sqlalchemy import select, delete, func
from sqlalchemy.ext.asyncio import AsyncSession

from models.favorite import Favorite
from models.news import News


# 检查是否收藏
async def check_favorite(db:AsyncSession,user_id:int,news_id:int):
    stmt=select(Favorite).where(Favorite.user_id==user_id,
                               Favorite.news_id==news_id)
    result=await db.execute(stmt)
    #返回bool值
    return result.scalar_one_or_none() is not None

#添加收藏
async def add_favorite(db:AsyncSession,user_id:int,news_id:int):
    data=Favorite(user_id=user_id,news_id=news_id)
    db.add(data)
    await db.commit()
    await db.refresh(data)
    return data

#删除收藏
async def remove_favorite(db:AsyncSession,news_id:int,user_id:int):
   stmt=delete(Favorite).where(Favorite.user_id==user_id,Favorite.news_id==news_id)
   result=await db.execute(stmt)
   await db.commit()
   return result.rowcount > 0

#收藏列表
class New:
    pass


async def favorite_list(db:AsyncSession,user_id:int,page:int=0,page_size:int=100):
    #获取总量
    count_query=select(func.count(Favorite.user_id)).where(Favorite.user_id==user_id)
    result=await db.execute(count_query)
    total=result.scalar_one()

    # 获取收藏列表 - 联表查询 join() + 收藏时间排序 + 分页
    # select(查询主体模型类, 字段别名).join(联合查询的模型类, 联合查询的条件).where().order_by().offset().limit()
    # 别名： Favorite.created_at.label("favorite_time")
    offset = (page - 1) * page_size
    # [
    #   (新闻对象, 收藏时间, 收藏id)
    # ]
    query = (select(News, Favorite.created_at.label("favorite_time"), Favorite.id.label("favorite_id"))
             .join(Favorite, Favorite.news_id == News.id)
             .where(Favorite.user_id == user_id)
             .order_by(Favorite.created_at.desc())
             .offset(offset).limit(page_size)
             )
    result=await db.execute(query)
    row=result.all()
    return row,total

#清空收藏列表
async def clear_favorite(db:AsyncSession,user_id:int):
    stmt=delete(Favorite).where(Favorite.user_id==user_id)
    result=await db.execute(stmt)
    await db.commit()
    return result.rowcount or 0
