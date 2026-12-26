from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Query

from cache.news_cache import get_catch_categories, set_catch_categories
from config.reids_conf import set_redis
from models.news import Category, News

# 获取分类列表
async def get_categories(db:AsyncSession,skip:int=0,limit:int=100):
    # 先从缓存中查找
    cache_categories = await get_catch_categories()
    if cache_categories:
        return cache_categories
    # 缓存没有,从数据库中查找

    stmt=select(Category).offset(skip).limit(limit)
    result=await db.execute(stmt)
    categories= result.scalars().all()#ORM对象
    """
    [
    <News(id=1, title='新闻标题1', content='新闻内容1', category_id=5, created_at=datetime.datetime(2026, 6, 8, 10, 30), updated_at=datetime.datetime(2026, 6, 8, 10, 30))>,
    <News(id=2, title='新闻标题2', content='新闻内容2', category_id=5, created_at=datetime.datetime(2026, 6, 8, 10, 35), updated_at=datetime.datetime(2026, 6, 8, 10, 35))>,
    <News(id=3, title='新闻标题3', content='新闻内容3', category_id=5, created_at=datetime.datetime(2026, 6, 8, 10, 40), updated_at=datetime.datetime(2026, 6, 8, 10, 40))>
    ]   
    """


    if categories:
        #写入缓存
        #jsonable_encoder()把ORM对象转换成字典
        categories=jsonable_encoder(categories)
        """
        [
    {
        "id": 1,
        "title": "新闻标题1",
        "content": "新闻内容1",
        "category_id": 5,
        "created_at": "2026-06-08T10:30:00",
        "updated_at": "2026-06-08T10:30:00",
        # ... 其他 News 模型的字段
    },
    {
    },...
]
        """
        await  set_catch_categories(categories)
    return  categories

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
