"""An MCP server with two tools that read the catalog. A client starts it and talks to it over standard input and output.

    python mcp_client.py     # starts this server and lists its tools
"""

from typing import Annotated

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field
from shop import PRODUCTS, search_products

server = MCPServer("lele-shop-catalog")
READ_ONLY = ToolAnnotations(read_only_hint=True)


@server.tool(annotations=READ_ONLY)
def find_products(
    text: Annotated[str, Field(description="One word of the product name, in the singular, such as 'mug'")],
) -> list[dict]:
    """Find products with their code, price, and stock."""
    found = search_products(text)
    if not found:
        raise ToolError(f"No product contains {text!r}. The shop sells: {', '.join(p['name'] for p in PRODUCTS.values())}.")
    return found


@server.tool(annotations=READ_ONLY)
def get_stock(code: Annotated[str, Field(description="The product code, such as MUG-350")]) -> int:
    """Get how many units of a product are in stock."""
    if code not in PRODUCTS:
        raise ToolError(f"There is no product {code!r}. Use find_products to find the code.")
    return PRODUCTS[code]["stock"]


if __name__ == "__main__":
    # Standard output belongs to the protocol. Never print() here: use logging, which writes to standard error.
    server.run("stdio")
