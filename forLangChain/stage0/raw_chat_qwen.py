import os,httpx,json
from dotenv import load_dotenv
load_dotenv(override=True)
#改成千问的api请求入口
url="https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
headers={
    "Content-type":"application/json",
    "Authorization":f"Bearer {os.getenv("DASHSCOPE_API_KEY")}"
}
body={
    "model":"qwen3.8-max-0902",
    "messages":[{"role":"user","content":"上午好"}]
}
# httpx.post写法对应LangChain写法中的invoke和sdk写法中的create
response2 = httpx.post(url,headers=headers,json=body,timeout=60)
# 输出纯文本
# print(response2.json()["choices"][0]["message"]["content"])
# httpx.post请求发送时通过json参数实现发送端的格式转化，
# 返回信息时本地python库和httpx通过jsonload实现返回内容到json格式的转化
# response2.json()目的是将response2的请求返回内容转换成json格式
# ["choices"]实现从多个候选答案中选择第一个
# [0]["message"]["content"]则实现从回复中找到真正的文本
# 输出原请求文本
print(response2.text)
print(response2.status_code)    
#httpx写法能拿到状态码是因为拿到了原始请求信息，状态码就在响应头上