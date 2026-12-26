

from fastapi import APIRouter,Depends,Query
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_db
from crud import news, news_cache

#prefix是路由的根路径，tags是路由的标签，用于在文档中显示
router=APIRouter(prefix="/api/news",tags=["news"])

#接口实现流程
#1.模块化路由
#2.定义模型类,models/news.py
#3.在crud文件夹里面创建文件,封装操作数据库的方法
#4.在路由处理函数里面调用crud封装好的方法,响应结果


#实现分类列表接口
@router.get("/categories")
async def get_categories(skip:int=0,limit:int=100,db:AsyncSession=Depends(get_db)):

    categories=await news.get_categories(db,skip,limit)
    return {
        "code":200,
        "message":"success",
        "data":categories
    }

#实现新闻列表查询
@router.get("/list")
async def get_news_list(
        category_id:int=Query(...,alias="categoryId"),  #为什么要用alias,因为前端传递的参数是categoryId,但是Python变量名不能有-
        page:int=1,
        page_size:int=Query(10,le=100,alias="pageSize"),
        db:AsyncSession=Depends(get_db)):
    offset=(page-1)*page_size
    news_list=await news.get_news_list(db,category_id,offset,page_size)
    total=await news.get_news_count(db,category_id)

    #是否还有更多
    # 跳过的+当前列表的数量<总量
    has_more=offset+len(news_list)<total
    return {
        "code":200,
        "message":"success",
        "data":{
            "list":news_list,
            "total":total,
            "hasMore":has_more

        }
    }

#获取新闻详情
@router.get("/detail")
async def get_news_detail(news_id:int=Query(...,alias="id"),
                          db:AsyncSession=Depends(get_db)):
    #返回对应id 的新闻的详情
    news_detail=await news.get_news_by_id(db,news_id)
    if not news_detail:
        return {
            "code": 404,
            "message": "新闻不存在",
            "data": None
        }
    flag=await news.update_news_views(db,news_id)
    if not flag:
        return {
            "code": 500,
            "message": "更新新闻浏览量失败",
            "data": None
        }

    result=await news.get_related_news(db,news_detail.id,news_detail.category_id)
    return {
        "code": 200,
        "message": "success",
        "data": {
            "id": news_detail.id,
            "title": news_detail.title,
            "content": news_detail.content,
            "image": news_detail.image,
            "author": news_detail.author,
            "publishTime": news_detail.publish_time,
            "categoryId": news_detail.category_id,
            "views": news_detail.views,
            "relatedNews": result
        }
    }
