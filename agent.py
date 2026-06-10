import json
import os
import time

from openai import OpenAI
from dotenv import load_dotenv

import tools.get_fake_weather as gw
import tools.get_real_weather as gfw
import tools.calculator as calc
import tools.small_tool as st

from tools.schema import TOOL_USE

load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

MODEL_NAME = "deepseek-reasoner"

# 命令分发表
COMMANDS = {
    "/model": lambda: print("> 可用模型: " + ", ".join([MODEL_NAME])),
    "/help":  lambda: print("> 输入查询，或输入 'model' 查看可用模型，输入 'exit' 退出"),
    "/time":  lambda: print("> 当前时间: " + time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()))
}

def process_tool_call(tool_name: str, tool_input: dict) -> str:
    """处理工具调用"""
    if tool_name == "get_weather_real":
        return gfw.get_weather_real(tool_input["city"])
    if tool_name == "calculate":
        return calc.calculate(tool_input["expression"])
    if tool_name == "get_time":
        return st.getTime()
    if tool_name == "search":
        return st.search(tool_input["query"])
    return json.dumps({"error": "未知工具"}, ensure_ascii=False)

def load_system_prompt():
    """加载系统提示词"""
    with open("./prompts/system.prompt.md", "r", encoding="utf-8") as f:
        return f.read()

class AgentSession:
    def __init__(self):
        self.messages = [{"role": "system", "content": load_system_prompt()}]
        self.load_agent_prompt()

    def load_agent_prompt(self):
        if not os.path.exists("AGENT.md"):
            return

        with open("AGENT.md", "r", encoding="utf-8") as f:
            self.messages[0]["content"] += "\n\n" + f.read()

    def _create_response(self):
        return client.chat.completions.create(
            model=MODEL_NAME,
            messages=self.messages,
            tools=TOOL_USE,
            temperature=0.7
        )

    def run_agent(self, user_message: str):
        self.messages.append({"role": "user", "content": user_message})

        response = self._create_response()

        # Agent Loop
        while response.choices[0].finish_reason == "tool_calls":
            assistant_message = response.choices[0].message

            self.messages.append({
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

            for tool_call in assistant_message.tool_calls:
                tool_name = tool_call.function.name
                tool_input = json.loads(tool_call.function.arguments)
                print(f"🔧 调用: {tool_name}({tool_input})")

                result = process_tool_call(tool_name, tool_input)
                print(f"📊 结果: {result}")

                self.messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result
                })

            response = self._create_response()

        final_response = response.choices[0].message.content
        print(f"\n🤖 助手: {final_response}")
        return final_response

def session_loop():
    session = AgentSession()
    while True:
        query = input("\n请输入查询 \n> ").strip()
        print("-" * 60)

        if not query:
            continue

        cmd = query.lower()
        if cmd == "/exit":
            break
        if cmd in COMMANDS:
            COMMANDS[cmd]()
            continue

        try:
            session.run_agent(query)
        except Exception as e:
            print(f"❌ 错误: {e}")

if __name__ == "__main__":
    print("欢迎使用 Agent001！")
    session_loop()
    # print(load_system_prompt())
