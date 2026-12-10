#统一管理所有接口层
import json
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from .config import setting
from .schemas import ChatRequest,ChatResponse
from .llm import chat,chat_stream

app=FastAPI(title="llm-gateway",version="0.1.0")
@app.get("/health")
async def method():
    return{"status":"ok"}

@app.get("/version")
async def method2():
    return{"model":setting.qwen_model}

@app.post("/chat", response_model=ChatResponse)           # ← 加 response_model
async def do_chat(req: ChatRequest):
    return await chat(req)   

@app.post("/chat/stream")
async def do_chat_stream(req: ChatRequest):
    return StreamingResponse(
        sse(req),                                   # sse(req) 只造了个生成器，一行没跑
        media_type="text/event-stream",             # 告诉浏览器"这是流，不是网页"
        headers={"Cache-Control": "no-cache"},
    )

async def sse(req: ChatRequest):
    """把 llm 吐的文字，包装成 SSE 帧。"""
    try:
        async for delta in chat_stream(req):
            yield f"data: {json.dumps({'delta': delta}, ensure_ascii=False)}\n\n"
            #     ↑固定前缀  ↑你自己的JSON            ↑别转成\u4f60  ↑两个换行=一帧
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"
    yield "data: [DONE]\n\n"                       
