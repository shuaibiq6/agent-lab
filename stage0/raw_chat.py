import os,json,httpx
from dotenv import load_dotenv
load_dotenv(override=True)
# 暴露api接口
url = "https://api.deepseek.com/chat/completions"
# header负责定义返回格式和请求身份
header = {
    "Content-Type":"application/json",
    "Authorization":f"Bearer {os.getenv("DEEPSEEK_API_KEY")}"
}#请求信息
# body负责指定模型和会话,temperature这些属性都在body里面配置
body = {
    "model":"deepseek-chat",
    "messages":[{"role":"user","content":"晚上好"}]
}#请求内容
response = httpx.post(url,headers=header,json=body,timeout=60)
print(response.status_code)
print(response.text)
