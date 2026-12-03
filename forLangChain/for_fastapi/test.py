from fastapi import FastAPI
import uvicorn,os
app = FastAPI()#创建应用实例
from dotenv import load_dotenv
load_dotenv(override=True)

@app.get("/health")#本质装饰器，一旦有人访问直接执行下面的method函数
async def method():
    return {"ok": True}

@app.get("/version")
async def method2():
    return{"model":os.getenv("QWEN_MODEL")}
if __name__ == "__main__":#只有在运行当前脚本才会执行后续内容
    uvicorn.run("test:app", host="127.0.0.1", port=8000, reload=True)
    #启动服务器并监听端口
