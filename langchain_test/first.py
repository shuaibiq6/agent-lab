# 通用兼容写法（ChatOpenAI）
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# 读取项目根目录的 .env
load_dotenv(override=True)

# qwen3.8 系列模型只在 OpenAI 兼容接口（/compatible-mode/v1）提供服务。
# 旧的 ChatTongyi 走 DashScope 原生接口（/api/v1），调用会报 url error。
llm = ChatOpenAI(
    model=os.getenv("QWEN_MODEL"),
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
    temperature=0.7,
)

if __name__ == "__main__":
    print(llm.invoke("你是千问的哪个模型？是千问3.8吗").content)
