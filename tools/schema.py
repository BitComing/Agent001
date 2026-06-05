
from pydantic import BaseModel, Field

# --- Pydantic模型：工具参数 ---

class ForecastParams(BaseModel):
    """天气预报查询参数"""
    city: str = Field(description="城市名称")

# 使用Pydantic生成工具定义
TOOL_USE = [
    {
        "type": "function",
        "function": {
            "name": "get_weather_real",
            "description": "获取指定城市真实的天气数据",
            "parameters": ForecastParams.model_json_schema(),
        }
    }
]