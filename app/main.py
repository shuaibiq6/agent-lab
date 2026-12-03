from fastapi import FastAPI
import os,uvicorn
from dotenv import load_dotenv
from config import setting
load_dotenv(override=True)

app=FastAPI()
@app.get("/health")
async def method():
    return{"ok":setting.qwen_model}

@app.get("/version")
async def method2():
    return{"model":os.getenv("QWEN_MODEL")}
if __name__ == "__main__":
    uvicorn.run("main:app",host="127.0.0.1",port=8000,reload=True)
