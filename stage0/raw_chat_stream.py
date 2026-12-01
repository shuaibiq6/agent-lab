import os, httpx, json
from dotenv import load_dotenv
load_dotenv(override=True)
url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"

with httpx.stream(
    "POST",
    url,
    headers={
        "Authorization": f"Bearer {os.getenv('DASHSCOPE_API_KEY')}",
        "Content-Type": "application/json"
    },
    json={
        "model": "qwen3.8-max-0902",
        "messages": [{"role": "user", "content": "晚上好"}],
        "stream": True
    },
    timeout=60
) as r:#将整个请求封装成r
    print(r.status_code)#打印状态码
    for line in r.iter_lines():#将请求返回内容分行
        if line.startswith("data: "):#输出内容date：之后的才是有效值，该if实现了对有效值的过滤保留
            data = line[6:]#date：占六个字符，从date:之后开始取并赋值给date
            if data == "[DONE]":#判断结束标志
                break
            obj = json.loads(data)  #通过jsonload实现返回内容的python字典化
            #思考模型返回的内容存在空帧，需要在返回前先判空       
            if obj.get("choices"):        #如果存在则打印，不存在则跳过  
                print(obj["choices"][0]["delta"].get("content", ""), end="", flush=True)
                #响应每次返回只有一个汉字，所以需要["delta"].get("content", "")取最新值，end实现不换行，加了 flush=True，每个字立刻强制刷到屏幕