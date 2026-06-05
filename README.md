# DeepSeek天气Agent

使用OpenAI库 + DeepSeek-v4-pro模型构建的AI Agent，支持调用天气工具。

## 功能特性

✅ **工具调用**: 模型自主决定何时调用天气工具
✅ **多工具支持**: 当前天气 + 天气预报
✅ **智能推理**: 模型可以综合多个工具结果进行分析
✅ **错误处理**: 完整的异常处理和日志

## 安装

```bash
# 安装依赖
pip install -r requirements.txt

# 配置API密钥
cp .env.example .env
# 编辑.env文件，填入你的DeepSeek API密钥
```

## 获取API密钥

1. 访问 [DeepSeek官网](https://platform.deepseek.com)
2. 注册并登录账户
3. 在API管理页面创建新的API密钥
4. 复制密钥到 `.env` 文件

## 使用

### 方案一：基础版本（推荐新手）

```bash
python weather_agent.py
```

特点：
- 代码更简洁，易于理解
- 包含详细的工具调用日志
- 内置模拟天气数据

### 方案二：进阶版本

```bash
python weather_agent_advanced.py
```

特点：
- 支持多个天气工具函数
- 增强的日志输出（带emoji图标）
- 更灵活的数据结构
- 适合生产环境

## 工具定义

### get_weather
获取指定城市的实时天气信息
- 参数: `city` (字符串) - 城市名称
- 返回: 温度、天气状况、湿度、风级等

### get_forecast（仅进阶版）
获取指定城市未来3天的天气预报
- 参数: `city` (字符串) - 城市名称  
- 返回: 每日高温、低温、天气状况

## 支持城市

- 北京
- 上海
- 广州

## 示例查询

```
"北京今天天气怎样？"
"上海未来三天会下雨吗？"
"对比一下北京和广州的天气"
"最近适合去哪个城市旅游？"
```

## 工作原理

```
1. 用户提问
   ↓
2. 模型分析问题，判断是否需要工具
   ↓
3. 如需要，模型返回工具调用请求
   ↓
4. Agent执行工具，获取数据
   ↓
5. 将数据返回给模型
   ↓
6. 模型综合分析，生成最终回答
```

## 自定义工具

### 添加新的工具函数

```python
# 1. 在tools列表中定义工具
tools = [
    {
        "type": "function",
        "function": {
            "name": "your_tool_name",
            "description": "工具描述",
            "parameters": {
                "type": "object",
                "properties": {
                    "param": {"type": "string", "description": "参数描述"}
                },
                "required": ["param"]
            }
        }
    }
]

# 2. 实现工具函数
def your_tool_name(param: str) -> str:
    # 实现逻辑
    return result

# 3. 在process_tool_call中添加处理
def process_tool_call(tool_name: str, tool_input: dict) -> str:
    if tool_name == "your_tool_name":
        return your_tool_name(tool_input["param"])
```

## 常见问题

**Q: 如何增加模型的工具调用倾向？**
A: 在`client.chat.completions.create()`中调整参数，但DeepSeek-v4-pro在这方面表现已经很好。

**Q: 支持并发工具调用吗？**
A: 当前版本是顺序执行的，可以通过修改循环逻辑实现并发。

**Q: 如何集成真实的天气API？**
A: 在工具函数中替换`requests.get()`调用真实API即可。

## 模型对比

- **deepseek-chat**: 更快，适合实时场景
- **deepseek-reasoner**: 更强大的推理能力，适合复杂分析

## 注意事项

- API调用会产生费用，请关注账户余额
- 生产环境建议添加速率限制和错误重试
- 敏感信息不要硬编码，使用环境变量

## 许可证

MIT
