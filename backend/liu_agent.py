import os
import asyncio
import logging
from datetime import datetime

from langchain.tools import Tool
from langchain_openai import ChatOpenAI
from recall_query import recall_answer
from rutuan_recall_query import rutuan_recall_answer
from zut_mcp import mcp_configs
from langgraph.prebuilt import create_react_agent
from langchain_mcp_tools import convert_mcp_to_langchain_tools
from langchain.callbacks.base import AsyncCallbackHandler


# 初始化 LLM（OpenAI）
_llm = ChatOpenAI(
    openai_api_base="https://chatapi.littlewheat.com/v1",
    openai_api_key="sk-DgMNurbu7w3ZtJaV1jPpTD5SGS9XugLnnfGp0Lm6dDn4Tk5O",
    model="gpt-4o",
    temperature=0
)


# 初始化日志器
def init_logger() -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO,
        format='\x1b[90m[%(levelname)s]\x1b[0m %(message)s'
    )
    return logging.getLogger()


# 时间工具
def get_current_time_tool(*args, **kwargs) -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# 自定义流式回调处理器
class MyStreamHandler(AsyncCallbackHandler):
    def __init__(self):
        self.accumulated_text = ""

    async def on_llm_new_token(self, token: str, **kwargs) -> None:
        print(token, end='', flush=True)
        self.accumulated_text += token


# 本地自定义工具
_tools = [
    Tool(
        name="GetCurrentTime",
        func=get_current_time_tool,
        description="用来获取当前时间"
    ),
    Tool(
        name="MultiRecallQueryTool",
        func=recall_answer,
        description="多路召回学院信息问答，输入问题即可返回综合结果"
    ),
    Tool(
        name="tudang_MultiRecallQueryTool",
        func=rutuan_recall_answer,
        description="多路召回入党入团问答，输入问题即可返回综合结果"
    )
]


# 异步执行函数（流式输出）
async def run(messages: str):
    cleanup = None
    try:
        # 加载 MCP 工具
        tools, cleanup = await convert_mcp_to_langchain_tools(
            mcp_configs,
            init_logger()
        )

        print("\n可用工具:", [tool.name for tool in tools + _tools])

        # 初始化流式回调处理器
        stream_handler = MyStreamHandler()

        # 创建 ReAct Agent
        agent = create_react_agent(
            _llm,
            tools + _tools
        )

        print('\x1b[33m输入问题:\x1b[0m ' + messages)
        print('\x1b[32m智能体回复:\x1b[0m', end='', flush=True)

        # 调用 agent，启用流式回调
        result = await agent.ainvoke(
            {'messages': messages},
            config={"callbacks": [stream_handler]}
        )

        print("\n\n\x1b[34m=== 智能体思考过程 ===\x1b[0m")
        for msg in result["messages"]:
            print(f"[{msg.__class__.__name__}]: {msg.content}")

        # ✅ 提取最终 AI 回复返回（非空）
        final_response = ""
        for msg in reversed(result["messages"]):
            if msg.__class__.__name__ == "AIMessage":
                final_response = msg.content
                break

        return final_response
    finally:
        if cleanup is not None:
            await cleanup()


# 同步包装调用
def run_agent(question: str, image_path: str = None) -> str:
    return asyncio.run(run(question))


# 测试示例
if __name__ == "__main__":
    question = "多久可以入党？"
    response = run_agent(question)
    print(f"\n\n最终回复结果: {response}")
