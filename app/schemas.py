#写pydantic模型校验类
from pydantic import BaseModel,Field#BaseModel是所有类创建的基类
#Field实现对类属性的字段加校验规则
from typing import Literal
#Literal["a", "b"] 表示"这个值只能是这几个字符串之一"

MAX_MESSAGES = 20
MAX_CONTENT = 4000

#三个角色：大模型客户端和服务端都是写代码的，服务端是调用接口的人（用户）
# 下面两个类都是作为大模型客户端发送给大模型服务端的内容
#定义大模型客户端发送的内容
# #Field规定没有default情况下，类的实例化必须传值
class Message(BaseModel):
    role:Literal["user","assistant","system"]="user"
    content:str=Field(max_length=MAX_CONTENT,min_length=1)
#定义服务端返回的内容
#messages传入的是一个列表，列表里每个元素都要符合 Message 模型结构，Pydantic 会自动校验/实例化。
class ChatRequest(BaseModel):
    messages:list[Message]=Field(max_length=MAX_MESSAGES,min_length=1)
    temperature:float=Field(default=0.7,ge=0,le=2.0)

#类的换行不出现逗号！！！
#Usage和ChatResponse都是大模型服务端返回给大模型客户端的内容
class Usage(BaseModel):
    prompt_tokens:int
    completion_tokens:int
    total_tokens:int

class ChatResponse(BaseModel):
    content:str
    usage:Usage
