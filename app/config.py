#对.env的搬运，安全性提高
from dotenv import load_dotenv
import os
from dataclasses import dataclass

load_dotenv(override=True)#整个项目文件只用load_dotenv执行这一次引入
#后续所有.env相关调用全都使用setting

def _must(name: str) -> str:
    v: str | None = os.getenv(key=name)
    if not v:
        raise RuntimeError(f"缺少环境变量{name}，检查.env")
    return v

@dataclass(frozen=True)#Frozen声明之后以下所有值不可变，但可以根据需要重新@dataclass
class Setting:
    qwen_api_key: str
    qwen_base_url: str
    qwen_model: str
    deepseek_api_key: str 
    deepseek_base_url: str
    deepseek_model: str

#将配置类实例化并引入真实值
setting = Setting(
    qwen_api_key=_must("DASHSCOPE_API_KEY"),
    qwen_base_url=_must("DASHSCOPE_BASE_URL"),
    qwen_model=_must("QWEN_MODEL"),
    deepseek_api_key=_must("DEEPSEEK_API_KEY"),
    deepseek_base_url=_must("DEEPSEEK_BASE_URL"),
    deepseek_model=_must("DEEPSEEK_MODEL")
)