import json
from typing import Any
import redis.asyncio as redis


REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0

# 创建 Redis 的连接对象
redis_client = redis.Redis(
    host=REDIS_HOST,    # Redis 服务器的主机地址
    port=REDIS_PORT,    # Redis 端口号
    db=REDIS_DB,        # Redis 数据库编号，0~15
    decode_responses=True  # 是否将字节数据解码为字符串
)

#设置和读取(字符串和列表或字典)
#读取:字符串
async def get_string(key):
    try:
        value = await redis_client.get(key)
        return value
    except Exception as e:
        print(f"Error: {e}")
        return None
#读取:列表或字典
async def get_list(key):
    try:
        value = await redis_client.get(key)
        if value:
            """
            Redis 本身不能直接存 Python 的 dict、list 这种对象。
            所以存复合数据（字典、列表）时，必须先做一步：
            json.dumps(字典/列表) → 把 Python 对象变成JSON 格式字符串，再塞进 Redis。
            举个存入例子：# 要存的字典
                user_info = {"id":1, "username":"test"}
                # 序列化：对象 → 字符串
                str_data = json.dumps(user_info)
                await redis_client.set("user:1", str_data)
                此时 Redis 里存的内容就是一段文本字符串：{"id":1,"username":"test"}
        2. json.loads(value) 到底干什么？
            你用 redis_client.get(key) 拿出来的 value，就是上面那段JSON 字符串。"{"id":1,"username":"test"}"
            json.loads() 的作用：反向解析，把 JSON 字符串还原回原本的 Python 字典 / 列表。{"id":1,"username":"test"};就是去掉了""
            """
            return json.loads(value)
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

#设置缓存
async def set_redis(key: str, value: Any, expire:int=3600):
    try:
        if isinstance(value, (dict,list)):
            value = json.dumps(value,ensure_ascii=False) # 解决中文乱码
        await redis_client.setex(key,expire,value)
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False
