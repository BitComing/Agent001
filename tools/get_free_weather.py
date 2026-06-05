import requests
import json

def get_coordinates(city_name):
    """
    根据城市名获取经纬度
    :param city_name: 城市名，如 "Beijing", "Shanghai"
    :return: 纬度 latitude, 经度 longitude
    """
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        "name": city_name,
        "count": 1,
        "language": "zh",
        "format": "json"
    }
    response = requests.get(url, params=params)
    data = response.json()
    
    if "results" in data:
        lat = data["results"][0]["latitude"]
        lon = data["results"][0]["longitude"]
        name = data["results"][0]["name"]
        return lat, lon
    else:
        return None, None

def get_weather_forecast(latitude, longitude):
    """
    获取实时天气和未来7天天气预报
    """
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": ["temperature_2m", "weather_code", "wind_speed_10m"],  # 实时数据
        "daily": ["temperature_2m_max", "temperature_2m_min", "weather_code"],  # 每日预报
        "timezone": "Asia/Shanghai",
        "forecast_days": 7  # 预报天数，最多16天
    }

    response = requests.get(url, params=params)
    data = response.json()
    
    # 解析实时天气
    current = data["current"]

    # 解析每日预报
    daily = data["daily"]
    data = []
    for i in range(7):
        date = daily["time"][i]
        t_max = daily["temperature_2m_max"][i]
        t_min = daily["temperature_2m_min"][i]
        code = daily["weather_code"][i]
        data.append({
            "date": date,
            "t_max": t_max,
            "t_min": t_min,
            "code": code
        })
    
    return json.dumps(data, ensure_ascii=False)

def get_weather_real(city: str) -> str:
    """获取指定城市的真实天气数据"""
    lat, lon = get_coordinates(city)
    if lat is not None and lon is not None:
        return get_weather_forecast(lat, lon)
    else:
        return json.dumps({"error": f"未找到{city}的经纬度信息"}, ensure_ascii=False)

if __name__ == "__main__":
    # 测试：获取北京经纬度
    lat, lon = get_coordinates("Beijing")

    # 使用北京经纬度获取天气
    if lat and lon:
        res = get_weather_forecast(lat, lon)
