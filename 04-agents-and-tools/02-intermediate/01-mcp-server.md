# A local MCP server

Your tools are Python functions inside your agent. The team of the catalog wants to offer its own tools, in its own program, and other
applications want to use them too. The Model Context Protocol (MCP) is a standard way to do that.

## Learning objectives

- Explain what MCP standardizes, and what it does not.
- Write a server with two tools that only read.
- Decide if you need MCP at all.

## Explanation

| Part | What it is | Here |
| --- | --- | --- |
| **Host** | The application with the model | Your agent |
| **Client** | The part of the host that talks to one server | `mcp_client.py`, next lesson |
| **Server** | A program that offers tools, data, or prompts | [`catalog_server.py`](../examples/catalog_server.py) |

A client asks a server for its list of tools, and then calls them by name. Messages are JSON-RPC. The model does not know MCP: the host
translates the tools into the same definitions as in level 01.

There are two ways to connect:

| Transport | The server is | Use it for |
| --- | --- | --- |
| **stdio** | A program that the client starts, on the same computer | Local tools, this level |
| **Streamable HTTP** | A service with an address | Several clients. It needs authorization, planned for level 03 |

### A tool

```python
@server.tool(annotations=READ_ONLY)
def get_stock(code: Annotated[str, Field(description="The product code, such as MUG-350")]) -> int:
    """Get how many units of a product are in stock."""
    if code not in PRODUCTS:
        raise ToolError(f"There is no product {code!r}. Use find_products to find the code.")
    return PRODUCTS[code]["stock"]
```

The library builds the definition from the function: the name, the docstring as the description, and the types as the schema. Everything from the
lesson about [designing tools](../01-beginner/02-designing-tools.md) is still true. `ToolError` is the error that the model can read.

`READ_ONLY` is an annotation that says "this tool changes nothing". It is information, not protection: nothing stops a server that lies. The
specification says that clients must consider annotations untrusted, unless the server is trusted.

### Do you need it?

MCP adds a program, a protocol, and a library. It pays when **different** applications use the same tools, or when another team owns them. If one
agent uses its own functions, keep the functions.

## Example

You do not start this server yourself. The client does it:

```bash
cd 04-agents-and-tools/examples
python mcp_client.py
```

The first lines are what the server offers:

```text
find_products: Find products with their code, price, and stock. {"text": {"description": "One word of the product name, in the singular, such as 'mug'", "type": "string"}}
get_stock: Get how many units of a product are in stock. {"code": {"description": "The product code, such as MUG-350", "type": "string"}}
```

If you run `python catalog_server.py` directly, nothing appears. It waits for JSON-RPC messages on standard input. Stop it with Ctrl+C.

The examples use version 2.4.1 of the Python library, with the specification of 2026-07-28. Many articles show an older library, with `FastMCP`
and a session. The ideas are the same, and the code is not.

## Common mistakes

- **`print()` in a stdio server.** Standard output belongs to the protocol. Use logging, which goes to standard error.
- **One tool for each endpoint of an API.** Offer what a model needs to answer questions, not the complete API.
- **Trusting the arguments because the client is yours.** A model wrote them.
- **Secrets in the results or in the errors.** They go into the context of a model that you may not control.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--a-local-mcp-server).

## Further reading

- [MCP: specification](https://modelcontextprotocol.io/specification/2026-07-28)
- [MCP: Python library](https://py.sdk.modelcontextprotocol.io/)
