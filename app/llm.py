#模型调用方法的创建，后续目的是引入到main的接口层
from openai import AsyncOpenAI
from .config import setting
from .schemas import ChatRequest

client = AsyncOpenAI(
    api_key=setting.qwen_api_key,
    base_url=setting.qwen_base_url,
    timeout=60,
    max_retries=2
)

async def chat(req: ChatRequest) -> dict:
    """调一次模型，拿完整结果。返回 {content, usage}。"""
    resp = await client.chat.completions.create(
        model=setting.qwen_model,                             
        messages=[m.model_dump() for m in req.messages],       # Message pydantic对象 → 字典
        temperature=req.temperature,
    )
    return {
        "content": resp.choices[0].message.content,   # choices 是候选列表，取第 0 个
        "usage": {                                     
            "prompt_tokens": resp.usage.prompt_tokens,
            "completion_tokens": resp.usage.completion_tokens,
            "total_tokens": resp.usage.total_tokens,
        },
    }

async def chat_stream(req:ChatRequest):
    stream= await client.chat.completions.create(
        model=setting.qwen_model,
                temperature=req.temperature,
                messages=[m.model_dump() for m in req.messages],#m是ChatRequest中Messages的元素，m,model_dump()实现pydantic对象向Python字典的转化
                stream=True,#定义为流式输出
    )
        
    
    async for chunk in stream:#chunk是strem响应返回的帧，一行一帧
        if not chunk.choices:#判断是否为最后一帧，因为只有最后一帧带usage
            continue
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta