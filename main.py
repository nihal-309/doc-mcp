import asyncio
import os
from contextlib import AsyncExitStack
import sys
from dotenv import load_dotenv
from mcp_client import MCPClient
from core.cli import CliApp
from core.cli_chat import CliChat
from core.ollama_service import OllamaService
from core.gemini_service import GeminiService

load_dotenv()

async def main() -> None:
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")
    ollama_model = os.getenv("OLLAMA_MODEL", "qwen3.5:4b")
    ollama_host = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    provider = os.getenv("PROVIDER", "ollama").lower()
    server_scripts = sys.argv[1:]
    use_uv = os.getenv("USE_UV", "0") == "1"

    async with AsyncExitStack() as stack:
        if provider == "gemini":
            llm = await stack.enter_async_context(
                GeminiService(model=gemini_model)
            )
        else:
            llm = await stack.enter_async_context(
                OllamaService(model=ollama_model, host=ollama_host)
            )
        await llm.verify_model()

        command = "uv" if use_uv else sys.executable
        prefix_args = ["run"] if use_uv else []
        doc_client = await stack.enter_async_context(
            MCPClient(
                command=command,
                args=[*prefix_args, "mcp_server.py"],
            )
        )
        clients = {"doc_client": doc_client}

        for i, server_script in enumerate(server_scripts):
            client_id = f"client_{i}_{server_script}"
            client = await stack.enter_async_context(
                MCPClient(
                    command=command,
                    args=[*prefix_args, server_script],
                )
            )
            clients[client_id] = client

        chat = CliChat(clients=clients, llm=llm)
        await chat.load_resources()

        cli = CliApp(chat)
        await cli.initialize()
        await cli.run()


if __name__ == "__main__":
    asyncio.run(main())
