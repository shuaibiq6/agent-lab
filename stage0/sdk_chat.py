#基于httpx裸调的sdk层封装
from openai import OpenAI
import os
from dotenv import load_dotenv
load_dotenv(override=True)
client= OpenAI(
    api_key = os.getenv("DASHSCOPE_API_KEY"),
    base_url ="https://dashscope.aliyuncs.com/compatible-mode/v1",
    timeout = 60,
    max_retries=3
    )
resp = client.chat.completions.create(
    model="qwen3.8-max-0902",
    messages=[{"role":"user","content":"who are you"}])
# completions是chat这个聊天领域下的一个动作，功能是补全会话
# 补全的对象是输入的message：开发者输入user视角的content，completions补全assitant的回复
print(resp.choices[0].message.content)
#sdk相较于裸调写法：用一个create实现了参数设置和请求发送，OpenAI实例实现了URL的拼接
#sdk写法中resp是一个对象，所以相对于httpx写法不需要转换格式，切换输出方式只需要采用不同方法
#sdk层将httpx层的状态码进行了封装，所以只要执行成功就是200
#sdk层相较于httpx写法多了一个max retries，实现了自动重复尝试
#因为resp这个对象不含statu_code这个属性，所以无法打印状态码