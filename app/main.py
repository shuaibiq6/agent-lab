import json
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, StreamingResponse

from .config import setting
from .llm import chat, chat_stream
from .schemas import ChatRequest

app = FastAPI(title="llm-gateway", version="0.2.0")


def pack(data, request_id, code: int = 0, message: str = "ok"):
    """把所有返回值套进同一个信封：{code,message,data,requestId}
    四字段的用处：code 给程序判断、message 给人看、data 放业务、requestId 用来对日志"""
    return {"code": code, "message": message, "data": data, "requestId": request_id}


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    """每个请求进来先发一个编号，出去时写进响应头。
    它包住所有路由，所以 /health 也有编号。"""
    rid = "req-" + uuid.uuid4().hex[:12]
    request.state.request_id = rid
    t0 = time.time()
    response = await call_next(request)
    response.headers["X-Request-Id"] = rid
    response.headers["X-Duration-Ms"] = str(int((time.time() - t0) * 1000))
    return response


@app.exception_handler(RequestValidationError)
async def on_422(request: Request, exc: RequestValidationError):
    """Pydantic 拦下来之后，FastAPI 默认吐一大坨 detail 列表（英文、嵌套、没法直接给前端）。
    这里换成你自己的错误码：code=40001，并指出是哪个字段出错。"""
    rid = getattr(request.state, "request_id", None)
    e = exc.errors()[0]
    return JSONResponse(
        status_code=422,
        content=pack(
            {"field": ".".join(str(x) for x in e["loc"]), "reason": e["type"]},
            rid, code=40001, message="参数不合法",
        ),
    )


@app.get("/health")
async def health(request: Request):
    return pack({"status": "ok"}, request.state.request_id)


@app.get("/version")
async def version(request: Request):
    return pack({"model": setting.qwen_model, "version": app.version}, request.state.request_id)


@app.post("/chat")
async def do_chat(req: ChatRequest, request: Request):
    return pack(await chat(req), request.state.request_id)


@app.post("/chat/stream")
async def do_chat_stream(req: ChatRequest, request: Request):
    return StreamingResponse(
        sse(req, request.state.request_id),
        media_type="text/event-stream; charset=utf-8",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


async def sse(req: ChatRequest, rid: str):
    """把 llm 吐的文字包成 SSE 帧。今天先不管心跳，12.16 再加。"""
    n = 0
    try:
        async for d in chat_stream(req):
            n += 1
            yield "event: delta\ndata: " + json.dumps(
                {"requestId": rid, "text": d}, ensure_ascii=False
            ) + "\n\n"
    except Exception as e:
        yield "event: error\ndata: " + json.dumps(
            {"requestId": rid, "code": 50301, "message": str(e), "retryable": True},
            ensure_ascii=False,
        ) + "\n\n"
        return
    yield "event: done\ndata: " + json.dumps(
        {"requestId": rid, "frames": n}, ensure_ascii=False
    ) + "\n\n"