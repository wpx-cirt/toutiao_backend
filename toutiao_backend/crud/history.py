#添加收藏
from datetime import datetime

from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession

from models.history import History
from models.news import News


async def add_history(db:AsyncSession,user_id:int,news_id:int):
    """
     添加历史记录
     """
    query = select(History).where(History.user_id == user_id, History.news_id == news_id)
    result = await db.execute(query)
    existing_history = result.scalar_one_or_none()
    if existing_history:
        existing_history.view_time = datetime.now()
        await db.commit()
        await db.refresh(existing_history)
        return existing_history
    else:
        history = History(user_id=user_id, news_id=news_id)
        db.add(history)
        await db.commit()
        await db.refresh(history)
        return history

#获取历史记录
async def history_list(db:AsyncSession,user_id:int,page:int=0,page_size:int=100):
    # 获取总量
    count_query = select(func.count(History.user_id)).where(History.user_id == user_id)
    result = await db.execute(count_query)
    total = result.scalar_one()
    # 获取历史记录 - 联表查询 join() + 浏览时间排序 + 分页
    offset = (page - 1) * page_size
    query = (select(News, History.view_time.label("history_time"), History.id.label("history_id"))
             .join(History, History.news_id == News.id)
             .where(History.user_id == user_id)
             .order_by(History.view_time.desc())
             .offset(offset).limit(page_size)
             )
    result = await db.execute(query)
    row = result.all()
    return row, total

#删除历史记录
async def delete_history(db:AsyncSession,news_id:int,user_id:int):
    """
    删除历史记录
    """
    stmt = delete(History).where(History.user_id == user_id, History.news_id == news_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount > 0
#清空历史记录
async def clear_history(db:AsyncSession,user_id:int):
    stmt = delete(History).where(History.user_id == user_id)
    result = await db.execute(stmt)
    await db.commit()
    return result.rowcount or 0


