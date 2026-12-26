from typing import List, Dict, Any

from config.reids_conf import get_list, set_redis

CATEGORIES_KEY="news:categories"


#获取新闻分类缓存
async def get_catch_categories():
    return await  get_list(CATEGORIES_KEY)

#写入新闻分类缓存,缓存的数据,过期时间
#分类 配置 7200 列表:600,详情等等
async def set_catch_categories(data:List[Dict[str,Any]],expire:int=7200):
   return await set_redis(CATEGORIES_KEY,data,expire)

