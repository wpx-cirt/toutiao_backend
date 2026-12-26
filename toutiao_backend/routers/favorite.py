from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from config.db_conf import get_db
from crud import news, favorite
from models.users import User
from schemas.favorite import FavoriteCheckResponse, FavoriteAddResponse, FavoriteListResponse
from utils.auth import get_user_by_token
from utils.response import success_response

router=APIRouter(prefix="/api/favorite",tags=["favorite"])

# 检查是否收藏
@router.get("/check")
async def check_favorite(news_id:int=Query(...,alias="newsId"),
                         user:User=Depends(get_user_by_token),
                         db:AsyncSession=Depends(get_db)):
    flag=await favorite.check_favorite(db,user.id,news_id)
    return success_response(message="操作成功",data= FavoriteCheckResponse(isFavorite=flag))

#添加收藏
@router.post("/add")
async def add_favorite(news_id: FavoriteAddResponse,
                       user:User=Depends(get_user_by_token),
                       db:AsyncSession=Depends(get_db)):
    result=await favorite.add_favorite(db,user.id,news_id.news_id)
    return success_response(message="添加成功")

#取消收藏
@router.delete("/remove")
async def remove_favorite(news_id: int=Query(...,alias="newsId"),
                          user:User=Depends(get_user_by_token),
                          db:AsyncSession=Depends(get_db)):
    result=await favorite.remove_favorite(db,news_id,user.id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="数据不存在")
    return success_response(message="取消成功")

#收藏列表
@router.get("/list")
async def favorite_list(user:User=Depends(get_user_by_token),
                        db:AsyncSession=Depends(get_db),
                        page: int = 1,
                        page_size: int = Query(10, le=100, alias="pageSize"),
                        ):
    rows,total=await favorite.favorite_list(db,user.id,page,page_size)
    favorite_list1=[{
        **newss.__dict__,
        "favorite_time": favorite_time,
        "favorite_id": favorite_id
    }for newss,favorite_time,favorite_id in rows]
    """
    [{
    "id": 1,
    "title": "新闻标题",
    "category_id": 3,
    "publish_time": datetime(2025, 1, 1),
    "favorite_id": 123,
    "favorite_time": datetime(2025, 1, 2)
    },
    {},{},....]
    """
    has_more=total>page_size*page
    data=FavoriteListResponse(list=favorite_list1,total=total,hasMore=has_more)
    return success_response(message="操作成功",data=data)


#清空收藏列表
@router.delete("/clear")
async def clear_favorite(user:User=Depends(get_user_by_token),
                         db:AsyncSession=Depends(get_db)):
    number=await favorite.clear_favorite(db,user.id)
    return success_response(message=f"清空了{number}数量")
