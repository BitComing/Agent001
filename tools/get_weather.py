import json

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