"""Use the tools of an MCP server in the agent of level 01. The loop does not change: only the origin of the tools does.

    python mcp_client.py "Do you have mugs? Tell me the prices."
"""

import json
import sys
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from agent import ToolError, run, show
from anyio.from_thread import start_blocking_portal
from mcp import Client, StdioServerParameters

SERVER = Path(__file__).parent / "catalog_server.py"
# The server says what it offers. This list says what we use: a new tool on the server is not a new tool for the agent.
ALLOWED = {"find_products", "get_stock"}


@dataclass
class RemoteTool:
    """The same two methods as Tool, but the work happens in the server."""

    name: str
    description: str
    schema: dict
    send: object

    def definition(self):
        function = {"name": self.name, "description": self.description, "parameters": self.schema}
        return {"type": "function", "function": function}

    def call(self, raw_arguments):
        try:
            arguments = json.loads(raw_arguments or "{}")
        except json.JSONDecodeError:
            raise ToolError("The arguments are not valid JSON.") from None
        if not isinstance(arguments, dict):
            raise ToolError("The arguments must be a JSON object.")
        result = self.send(self.name, arguments)
        if result.is_error:
            raise ToolError(" ".join(part.text for part in result.content if part.type == "text"))
        return result.structured_content


@contextmanager
def remote_tools(target, allowed=ALLOWED):
    """Connect to a server and give its allowed tools. `target` is a command to start, or a server object in tests."""
    # The MCP client is asynchronous and our loop is not. The portal runs the client in another thread.
    with start_blocking_portal() as portal, portal.wrap_async_context_manager(Client(target)) as client:
        offered = portal.call(client.list_tools).tools
        yield [
            RemoteTool(tool.name, tool.description or "", tool.input_schema, lambda name, args: portal.call(client.call_tool, name, args))
            for tool in offered
            if tool.name in allowed
        ]


def main():
    question = sys.argv[1] if len(sys.argv) > 1 else "Do you have mugs? Tell me the prices."
    # The server gets no environment variable that it does not need, such as a key.
    with remote_tools(StdioServerParameters(command=sys.executable, args=[str(SERVER)])) as tools:
        for tool in tools:
            print(f"{tool.name}: {tool.description} {json.dumps(tool.schema['properties'])}")
        show(run(question, tools))


if __name__ == "__main__":
    main()
