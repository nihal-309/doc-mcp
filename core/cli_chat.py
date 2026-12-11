import re
from typing import Any
from core.llm import LLMService
from mcp_client import MCPClient

MAX_TOOL_ROUNDS = 8


class CliChat:
    def __init__(self, clients: dict[str, MCPClient], llm: LLMService) -> None:
        self.clients = clients
        self.llm = llm
        self.messages: list[dict[str, Any]] = []
        self.tools: list[dict[str, Any]] = []
        self.tool_bindings: dict[str, tuple[MCPClient, str]] = {}
        self.initialized = False
        self.resources = {}
        self.trace: list[dict[str, Any]] = []   # tool calls from the last ask(), for evals
        self.resource_trace: list[dict[str, Any]] = []   # @mention resource reads from the last ask(), for evals

    async def load_resources(self):
        for client_name, client in self.clients.items():
            resources = await client.list_resources()
            for resource in resources:
                uri = str(resource.uri)
                if uri == "docs://documents":
                    doc_names = await client.read_resource(uri)
                    for doc_name in doc_names:
                        self.resources[doc_name] = {
                            "client": client,
                            "uri": f"docs://documents/{doc_name}"
                        }
                else:
                    self.resources[resource.name] = {
                        "client": client,
                        "uri": uri
                    }

    async def initialize(self) -> None:
        if self.initialized:
            return

        for client_id, client in self.clients.items():
            for tool in await client.list_tools():
                tool_name = self._unique_tool_name(client_id, tool.name)
                self.tool_bindings[tool_name] = (client, tool.name)
                self.tools.append(
                    {
                        "type": "function",
                        "function": {
                            "name": tool_name,
                            "description": tool.description or tool.name,
                            "parameters": tool.input_schema,
                        },
                    }
                )
        self.initialized = True

    async def ask(self, prompt: str) -> str:
        if not self.initialized:
            raise RuntimeError("Initialize the chat before sending messages")

        processed_prompt = prompt
        self.resource_trace = []
        for resource_name, resource_info in self.resources.items():
            mention = f"@{resource_name}"
            if mention in processed_prompt:
                content = await resource_info["client"].read_resource(
                    resource_info["uri"]
                )
                self.resource_trace.append(
                    {"name": resource_name, "uri": resource_info["uri"]}
                )
                processed_prompt = processed_prompt.replace(
                    mention,
                    f"@{resource_name}\n[Document Content of {resource_name}:\n{content}\n]"
                )

        self.messages.append({"role": "user", "content": processed_prompt})
        self.trace = []

        for _ in range(MAX_TOOL_ROUNDS):
            reply = await self.llm.chat(self.messages, self.tools)
            self.messages.append({
                "role": "assistant",
                "content": reply.text,
                "tool_calls": [{"name": c.name, "args": c.args} for c in reply.tool_calls],
                "raw": reply.raw,
            })
            if not reply.tool_calls:
                return reply.text
            for call in reply.tool_calls:
                output = await self._run_tool(call)
                self.messages.append({"role": "tool", "name": call.name, "content": output})

        return "Stopped: too many tool calls in one turn."

    async def _run_tool(self, call) -> str:
        binding = self.tool_bindings.get(call.name)
        if binding is None:
            output = f"Error: unknown tool '{call.name}'"
        else:
            client, original_name = binding
            try:
                result = await client.call_tool(original_name, call.args)
                texts = [b.text for b in result.content if getattr(b, "text", None)]
                output = "\n".join(texts) or "(empty result)"
                if getattr(result, "is_error", False):
                    output = f"Error: {output}"
            except Exception as e:
                output = f"Error: {e}"
        self.trace.append({
            "tool": binding[1] if binding else call.name,
            "args": call.args,
            "output": output,
        })
        return output

    def _unique_tool_name(self, client_id: str, tool_name: str) -> str:
        base_name = re.sub(r"[^A-Za-z0-9_]", "_", f"{client_id}_{tool_name}")
        base_name = re.sub(r"_+", "_", base_name).strip("_")
        if not base_name or base_name[0].isdigit():
            base_name = f"tool_{base_name}"

        unique_name = base_name
        suffix = 2
        while unique_name in self.tool_bindings:
            unique_name = f"{base_name}_{suffix}"
            suffix += 1
        return unique_name
