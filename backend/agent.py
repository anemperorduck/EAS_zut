import os
from datetime import datetime
from langchain.tools import Tool
from langchain_openai import ChatOpenAI
from recall_query import recall_answer
from rutuan_recall_query import rutuan_recall_answer
from xueke_recall_query import xueke_recall_answer
from shetuan_recall_query import st_recall_answer
from xuekejingsai_recall_query import xkjs_recall_answer
from chuan import add_string_to_faiss
from cha import query_faiss_vector_store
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
    Tool(
        name="MultiRecallQueryTool",
        func=recall_answer,
        description="多路召回学院信息问答，输入问题即可返回综合结果"
    ),
    Tool(
        name="tudang_MultiRecallQueryTool",
        func=rutuan_recall_answer,
        description="多路召回入党入团问答，输入问题即可返回综合结果"
    ),
    Tool(
        name="xueke_MultiRecallQueryTool",
        func=xueke_recall_answer,
        description="多路召回学科的期末考试试卷，输入问题即可返回综合结果"
    ),
        Tool(
        name="st_MultiRecallQueryTool",
        func=st_recall_answer,
        description="多路召回社团信息的问答，输入问题即可返回综合结果"
    ),
        Tool(
        name="xkjs_MultiRecallQueryTool",
        func=xkjs_recall_answer,
        description="多路召回学科竞赛信息的问答，输入问题即可返回综合结果"
    ),
    Tool(
        name="add_string_to_faiss",
        func=add_string_to_faiss,
        description="动态问答上传，到FAISS向量存储，需要传入一个字符串到FAISS向量存储"
    ),
    Tool(
        name="query_faiss_vector_store",
        func=query_faiss_vector_store,
        description="动态问答查询，FAISS向量存储，输入问题即可返回综合结果"
    )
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
            if len(res)>=40:
                res = '\nCall Fucntion Finally\n'
            yield res
            # asyncio.sleep(0.01)
        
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
    # 学院信息查测试
    question = "问题类型，动态问答上传：我今天在三号教学楼捡到了一个耳机"
    asyncio.run(stream_out(question))