# Standard library imports
import asyncio
import logging
import os
import sys
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters
import requests
import json

mcp_configs = {
            "zut-mcp": {
                "timeout": 60,
                "type": "stdio",
                "command": "/home/zutnlp203/zqh/baishitong/backend/MCP/zut/.venv/bin/zut-mcp",
                "args": [],
                "env":{
                    "ZUT_FOOD_PATH": "/home/zutnlp203/zqh/baishitong/backend/ZUT_food.csv"
                }
            }
        }