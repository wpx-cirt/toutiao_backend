from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

def success_response(message:str="操作成功",data=None):
    content={
        "code":200,
        "message":message,
        "data":data
    }
    #目标:把任何的FastAPI,Pydantic,ORM对象,都要正常响应+code,message,data
    #jsonable_encoder(content),如果data是对象,就将其转成字典
    """
    {
    'code': 200,
    'message': '成功',
    'data': {
        'id': 1,
        'name': '张三',
        'create_at': '2026-11-26T00:00:00'
    }
}
    """
    return JSONResponse(content=jsonable_encoder(content))
    #经过JSONResponse(content=jsonable_encoder(content)),得到的是JSON 字符串**（双引号，前端收到的报文）
