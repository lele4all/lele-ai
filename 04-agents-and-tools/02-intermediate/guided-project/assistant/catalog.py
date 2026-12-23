"""The tools of the catalog MCP server, as tools of the agent."""

import json
from contextlib import contextmanager
from dataclasses import dataclass

from anyio.from_thread import start_blocking_portal
from mcp import Client

from assistant.agent import ToolError

# The server says what it offers. This list says what the assistant uses.
ALLOWED = {"list_products", "find_products"}


@dataclass
class RemoteTool:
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
def catalog_tools(server):
    """Connect for one question. `server` is an address, or a server object in tests."""
    with start_blocking_portal() as portal, portal.wrap_async_context_manager(Client(server)) as client:
        yield [
            RemoteTool(tool.name, tool.description or "", tool.input_schema, lambda name, args: portal.call(client.call_tool, name, args))
            for tool in portal.call(client.list_tools).tools
            if tool.name in ALLOWED
        ]
