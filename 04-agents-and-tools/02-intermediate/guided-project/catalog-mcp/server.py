"""An MCP server that lets a model read the catalog. It offers nothing that writes, although the catalog service can."""

import json
import os
import urllib.request
from typing import Annotated

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations
from pydantic import Field

server = MCPServer("lele-shop-catalog")
READ_ONLY = ToolAnnotations(read_only_hint=True)
MOST = 20


def products():
    """Read the products and keep only the fields that the model needs."""
    try:
        with urllib.request.urlopen(f"{os.environ['CATALOG_URL']}/products", timeout=5) as reply:
            return [{"name": p["name"], "price": f"{p['price']} EUR"} for p in json.load(reply)]
    except (OSError, ValueError) as error:
        raise ToolError("The catalog does not answer now. Do not try again.") from error


@server.tool(annotations=READ_ONLY)
def list_products() -> list[dict]:
    """List the products that the shop sells, with their prices. Use it to compare products."""
    return products()[:MOST]


@server.tool(annotations=READ_ONLY)
def find_products(
    word: Annotated[str, Field(description="One word of the product name, in the singular, such as 'mug'", max_length=50)],
) -> list[dict]:
    """Find products by name, with their prices."""
    everything = products()
    found = [p for p in everything if word.lower() in p["name"].lower()]
    if not found:
        raise ToolError(f"No product contains {word!r}. The shop sells: {', '.join(p['name'] for p in everything[:MOST])}.")
    return found[:MOST]


if __name__ == "__main__":
    # Accept only requests that were sent to this name. A web page that you visit cannot call the server through your browser.
    hosts = TransportSecuritySettings(allowed_hosts=["127.0.0.1:8001", "localhost:8001"])
    server.run("streamable-http", host="0.0.0.0", port=8001, stateless_http=True, transport_security=hosts)
