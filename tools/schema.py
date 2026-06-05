
from pydantic import BaseModel, Field

# --- Pydantic模型：工具参数 ---

class ForecastParams(BaseModel):
    """天气预报查询参数"""
    city: str = Field(description="城市名称")

class CalculateParams(BaseModel):
    """计算工具参数"""
    expression: str = Field(description="数学表达式字符串，如 '2 + 3 * 4' 或 'sqrt(16) + sin(pi/2)'")

# 使用Pydantic生成工具定义
TOOL_USE = [
    {
        "type": "function",
        "function": {
            "name": "get_time",
            "description": "获取当前时间",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search",
            "description": "使用 DuckDuckGo 搜索网页，返回每个结果的标题、摘要和 URL",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索关键词"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather_real",
            "description": "获取指定城市真实的天气数据",
            "parameters": ForecastParams.model_json_schema(),
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "安全地计算数学表达式，支持基本运算符和math模块中的常用函数",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "数学表达式字符串，如 '2 + 3 * 4' 或 'sqrt(16) + sin(pi/2)'"
                    }
                },
                "required": ["expression"]
            }
        }
    }
]