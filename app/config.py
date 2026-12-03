from dotenv import load_dotenv
import os
from dataclasses import dataclass

load_dotenv(override=True)

def _must(name: str) -> str:
    v: str | None = os.getenv(key=name)
    if not v:
        raise RuntimeError(f"缺少环境变量{name}，检查.env")
    return v

@dataclass(frozen=True)
class Setting:
    qwen_api_key: str
    qwen_base_url: str
    qwen_model: str
    deepseek_api_key: str 
    deepseek_base_url: str
    deepseek_model: str

setting = Setting(
    qwen_api_key=_must("DASHSCOPE_API_KEY"),
    qwen_base_url=_must("DASHSCOPE_BASE_URL"),
    qwen_model=_must("QWEN_MODEL"),
    deepseek_api_key=_must("DEEPSEEK_API_KEY"),
    deepseek_base_url=_must("DEEPSEEK_BASE_URL"),
    deepseek_model=_must("DEEPSEEK_MODEL")
)
if __name__ == "__main__":
    print(setting.qwen_model)