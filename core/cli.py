from core.cli_chat import CliChat
from prompt_toolkit import PromptSession
from core.resource_completer import ResourceCompleter

class CliApp:
    def __init__(self, chat: CliChat) -> None:
        self.chat = chat
        self.prompt_session = PromptSession(
            completer=ResourceCompleter(self.chat.resources),
            complete_while_typing=True
        )

    async def initialize(self) -> None:
        await self.chat.initialize()
        print("Connected to the model and MCP servers. Type /exit to quit.")
        print("Available MCP tools:")
        for tool in self.chat.tools:
            print("-", tool["function"]["name"])

    async def run(self) -> None:
        while True:
            try:
                prompt = await self.prompt_session.prompt_async("You: ")
            except EOFError:
                print()
                return

            if prompt.lower() in {"/exit", "/quit"}:
                return
            if not prompt:
                continue

            try:
                response = await self.chat.ask(prompt)
                print(f"\nAssistant: {response}")
            except Exception as e:
                print(f"\nError: {e}")
