from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Query

from models.news import Category, News

# 获取分类列表
async def get_categories(db:AsyncSession,skip:int=0,limit:int=100):
    stmt=select(Category).offset(skip).limit(limit)
    result=await db.execute(stmt)
    return result.scalars().all()
# 获取新闻列表
async def get_news_list(
        db:AsyncSession,
        category_id:int,
        skip:int=0,
        limit:int=100):
    stmt=select(News).where(News.category_id==category_id).offset(skip).limit(limit)
    result=await db.execute(stmt)
    return result.scalars().all()
# 获取新闻数量
async def get_news_count(db:AsyncSession,category_id:int):
    stmt=select(func.count(News.id)).where(News.category_id==category_id)
    result=await db.execute(stmt)
    return result.scalar_one() #只能有一个结果,否则报错

# 获取新闻详情
async def get_news_by_id(db:AsyncSession,news_id:int):
    stmt=select(News).where(News.id==news_id)
    result=await db.execute(stmt)
    return result.scalar_one_or_none()
# 更新新闻浏览量
async def update_news_views(db:AsyncSession,news_id:int):
    stmt=update( News).where(News.id==news_id).values(views=News.views+1)
    result=await db.execute(stmt)

    await db.commit()
    return result.rowcount>0
    #更新+检查数据库是否真的命中了数据->命中了返回ture
    #rowscount判断是否命中了 数据
#获取新闻的相关新闻
async def get_related_news(db:AsyncSession,news_id:int,category_id:int,limit:int=5):
    stmt=(select(News).
          where(News.id!=news_id,
                News.category_id==category_id)
          .order_by(News.views.desc(),
                    News.publish_time.desc())
          .limit(limit))
    result=await db.execute(stmt)
    #return result.scalars().all()
    news=result.scalars().all()
    #使用列表推导式,返回核心信息
    return [{
        "id": news_detail.id,
        "title": news_detail.title,
        "content": news_detail.content,
        "image": news_detail.image,
        "author": news_detail.author,
        "publishTime": news_detail.publish_time,
        "categoryId": news_detail.category_id,
        "views": news_detail.views,
    }for news_detail in news]
