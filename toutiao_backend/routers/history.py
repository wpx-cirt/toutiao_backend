from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_db
from models.users import User
from crud import history
from schemas.history import HistoryAddRequest,  HistoryListResponse
from utils.auth import get_user_by_token
from utils.response import success_response

router=APIRouter(prefix="/api/history",tags=["history"])
@router.post("/add")
async def add_history(data: HistoryAddRequest,
                      user: User = Depends(get_user_by_token),
                      db: AsyncSession = Depends(get_db)):
    """
    添加历史记录
    """
    result = await history.add_history(db, user.id, data.news_id)
    return success_response(message="添加成功", data=result)


# 获取历史记录
@router.get("/list")
async def get_history_list(user:User=Depends(get_user_by_token),
                        db:AsyncSession=Depends(get_db),
                        page: int = 1,
                        page_size: int = Query(10, le=100, alias="pageSize"),
                        ):
    rows, total = await history.history_list(db, user.id, page, page_size)
    """
  history_list1 = [
    HistoryNewsItemResponse(**{
        **newss.__dict__,
        "view_time": history_time,
        "history_id": history_id
    })
    for newss, history_time, history_id in rows
]
    """
    history_list1=[{
        **newss.__dict__,
        "view_time": history_time,
        "history_id": history_id
    }for newss,history_time,history_id in rows]

    has_more = total > page_size * page
    """
      HistoryListResponse(
                list=history_list1,
                total=total,
                hasMore=has_more
            )
    """

    data =HistoryListResponse(list=history_list1, total=total, hasMore=has_more)
    return success_response(message="操作成功", data=data)

@router.delete("/delete/{history_id}")
async def delete_history(history_id: int,
                         user: User = Depends(get_user_by_token),
                         db: AsyncSession = Depends(get_db)):
    """
    删除历史记录
    """
    result = await history.delete_history(db, history_id, user.id)
    return success_response(message="删除成功")

@router.delete("/clear")
async def clear_history(user: User = Depends(get_user_by_token),
                        db: AsyncSession = Depends(get_db)):
    """
    清空历史记录
    """
    result = await history.clear_history(db, user.id)
    return success_response(message="清空成功")
