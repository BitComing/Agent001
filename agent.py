import json
import requests
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

# 初始化DeepSeek客户端
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

# 定义天气工具
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的实时天气信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称"
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_forecast",
            "description": "获取指定城市未来3天的天气预报",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称"
                    }
                },
                "required": ["city"]
            }
        }
    }
]

# 模拟天气数据库
WEATHER_DB = {
    "北京": {
        "current": {"temperature": 28, "condition": "晴天", "humidity": 45, "wind": "3级"},
        "forecast": [
            {"day": "明天", "high": 30, "low": 22, "condition": "多云"},
            {"day": "后天", "high": 28, "low": 20, "condition": "晴天"},
            {"day": "大后天", "high": 25, "low": 18, "condition": "小雨"}
        ]
    },
    "上海": {
        "current": {"temperature": 26, "condition": "多云", "humidity": 65, "wind": "2级"},
        "forecast": [
            {"day": "明天", "high": 27, "low": 23, "condition": "多云"},
            {"day": "后天", "high": 28, "low": 24, "condition": "晴天"},
            {"day": "大后天", "high": 26, "low": 22, "condition": "阴天"}
        ]
    },
    "广州": {
        "current": {"temperature": 32, "condition": "晴天", "humidity": 55, "wind": "4级"},
        "forecast": [
            {"day": "明天", "high": 33, "low": 26, "condition": "晴天"},
            {"day": "后天", "high": 32, "low": 25, "condition": "多云"},
            {"day": "大后天", "high": 30, "low": 24, "condition": "小雨"}
        ]
    }
}

def get_weather(city: str) -> str:
    """获取当前天气"""
    if city in WEATHER_DB:
        return json.dumps(WEATHER_DB[city]["current"], ensure_ascii=False)
    return json.dumps({"error": f"未找到{city}的天气信息"}, ensure_ascii=False)

def get_forecast(city: str) -> str:
    """获取天气预报"""
    if city in WEATHER_DB:
        return json.dumps(WEATHER_DB[city]["forecast"], ensure_ascii=False)
    return json.dumps({"error": f"未找到{city}的预报信息"}, ensure_ascii=False)

def process_tool_call(tool_name: str, tool_input: dict) -> str:
    """处理工具调用"""
    if tool_name == "get_weather":
        return get_weather(tool_input["city"])
    elif tool_name == "get_forecast":
        return get_forecast(tool_input["city"])
    return json.dumps({"error": "未知工具"}, ensure_ascii=False)

def run_weather_agent(user_message: str):
    """运行天气Agent主循环"""
    print(f"\n用户: {user_message}")
    print("-" * 60)

    messages = [{"role": "user", "content": user_message}]

    # 首次调用模型
    response = client.chat.completions.create(
        model="deepseek-reasoner",
        messages=messages,
        tools=tools,
        temperature=0.7
    )

    # Agent循环
    while response.choices[0].finish_reason == "tool_calls":
        assistant_message = response.choices[0].message

        # 保存助手消息
        messages.append({
            "role": "assistant",
            "content": assistant_message.content or "",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                } for tc in assistant_message.tool_calls
            ]
        })

        # 执行工具调用并逐个添加工具结果
        for tool_call in assistant_message.tool_calls:
            tool_name = tool_call.function.name
            tool_input = json.loads(tool_call.function.arguments)

            print(f"🔧 调用: {tool_name}({tool_input})")
            result = process_tool_call(tool_name, tool_input)
            print(f"📊 结果: {result}")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })

        # 继续调用模型
        response = client.chat.completions.create(
            model="deepseek-reasoner",
            messages=messages,
            tools=tools,
            temperature=0.7
        )

    # 输出最终结果
    final_response = response.choices[0].message.content
    print(f"\n🤖 助手: {final_response}")
    return final_response

if __name__ == "__main__":
    # 测试不同场景
    test_queries = [
        "北京今天天气怎样？"
    ]

    for query in test_queries:
        try:
            run_weather_agent(query)
        except Exception as e:
            print(f"❌ 错误: {e}")
        print("\n" + "=" * 60)
