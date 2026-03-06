import os
from datetime import datetime
from langchain.tools import Tool
from langchain_openai import ChatOpenAI
# from recall_query import recall_answer
# from rutuan_recall_query import rutuan_recall_answer
import asyncio
from zut_mcp import mcp_configs
from langgraph.prebuilt import create_react_agent
from langchain_mcp_tools import convert_mcp_to_langchain_tools
import logging
from langchain.callbacks import StdOutCallbackHandler  # 导入回调处理器

# 全局变量
_llm = ChatOpenAI(
    openai_api_base="https://chatapi.littlewheat.com/v1",
    openai_api_key="sk-DgMNurbu7w3ZtJaV1jPpTD5SGS9XugLnnfGp0Lm6dDn4Tk5O",
    model="gpt-4o",
    temperature=0
)

# 初始化日志
def init_logger() -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO,
        format='\x1b[90m[%(levelname)s]\x1b[0m %(message)s'
    )
    return logging.getLogger()

def get_current_time_tool(*args, **kwargs) -> str:
    """返回当前的时间，格式为 YYYY-MM-DD HH:MM:SS"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

_tools = [
    Tool(
        name="GetCurrentTime",
        func=get_current_time_tool,
        description="用来获取当前时间"
    ),
]

async def run(messages):  # 运行接口函数
    try:
        tools, cleanup = await convert_mcp_to_langchain_tools(
            mcp_configs,
            init_logger()
        )  # 获得工具
        print("可用工具:", [tool.name for tool in tools + _tools])

        # 创建回调处理器，用于打印中间步骤
        callbacks = [StdOutCallbackHandler()]

        # 创建 agent，并传入回调
        agent = create_react_agent(
            _llm,
            tools + _tools,
        )

        print('\x1b[33m')  # color to yellow
        print('输入文本: ' + messages)
        print('\x1b[0m')   # reset the color

        # 运行 agent，并启用回调以捕获中间步骤
        result = await agent.ainvoke({'messages': messages}, config={"callbacks": callbacks})

        # 打印完整的消息历史，包含思考过程
        print("\n=== 智能体思考过程 ===")
        for msg in result["messages"]:
            print(f"[{msg.__class__.__name__}]: {msg.content}")
        
        return result  # 直接返回整体结果
    finally:
        if cleanup is not None:
            await cleanup()

async def stream(messages):  # 运行接口函数
    try:
        tools, cleanup = await convert_mcp_to_langchain_tools(
            mcp_configs,
            init_logger()
        )  # 获得工具
        print("可用工具:", [tool.name for tool in tools + _tools])

        # 创建回调处理器，用于打印中间步骤
        # callbacks = [StdOutCallbackHandler()]

        # 创建 agent，并传入回调
        agent = create_react_agent(
            _llm,
            tools + _tools,
        )

        print('\x1b[33m')  # color to yellow
        print('输入文本: ' + messages)
        print('\x1b[0m')   # reset the color

        # 运行 agent，并启用回调以捕获中间步骤
        result = agent.astream({'messages': messages}, stream_mode="messages")

        async for chunk in result:
            res = chunk[0].content
            if len(res)>=20:
                res = '\nCall Fucntion Finally\n'
            yield res
            asyncio.sleep(0.01)
        
    finally:
        if cleanup is not None:
            await cleanup()

def run_agent(question: str, image_path: str = None) -> str:
    full_question = question  # + "\n使用中文回答\n***重要的***: 你需要先查看自己有什么工具. 再根据用户描述选择适合的工具!"
    # 包装为消息格式
    messages = full_question
    res = asyncio.run(run(messages))
    return res["messages"][-1].content

async def stream_out(messages):
    print('---开始打印')
    async for x in stream(messages):
        print('\x1b[33m'+str(x)+"\x1b[0m", end='', flush=True)
# 示例调用
if __name__ == "__main__":
    # 学院信息查询测试
    question = "帮我找找学校周围关于兰州拉面的店铺, 给我推荐5家"
    asyncio.run(stream_out(question))