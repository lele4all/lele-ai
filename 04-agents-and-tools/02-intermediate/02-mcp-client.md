# An MCP client

Now use the tools of the server in your agent. The loop of level 01 does not change at all, and that is the point.

## Learning objectives

- Turn the tools of a server into tools of your agent.
- Choose which tools of a server your agent may use.
- Say which risks a server brings.

## Explanation

The loop needs three things from a tool: a name, `definition()`, and `call()`. In [`mcp_client.py`](../examples/mcp_client.py), `RemoteTool` has
the same three, and its `call()` sends the arguments to the server.

```mermaid
sequenceDiagram
    participant M as Model
    participant A as Agent (host)
    participant S as catalog_server.py
    A->>S: list tools
    S-->>A: find_products, get_stock
    A->>M: question + definitions
    M-->>A: find_products(text="mug")
    A->>S: call find_products
    S-->>A: result
    A->>M: result
    M-->>A: answer
```

The library is asynchronous and the loop is not, so the client runs in another thread, behind what `anyio` calls a portal. In an asynchronous
application, such as a web service, you would write the loop with `await` instead.

### The list of what you use

```python
ALLOWED = {"find_products", "get_stock"}
```

The server says what it **offers**. This list says what you **use**. Without it, the team of the catalog can add `delete_product` tomorrow, and your
agent can delete products without any change in your code.

### What a server can do to you

| Risk | Protection |
| --- | --- |
| The server is a program that runs on your computer, with your permissions | Install only servers that you trust, and pin the version |
| It reads your environment variables | The library passes only a few basic ones. Add a key only if the server needs it |
| The description of a tool is a text that your model reads, and can contain instructions | Read the descriptions, and again when they change |
| Results can contain hostile text | The next lesson |

## Example

```bash
python mcp_client.py "Do you have mugs? Tell me the prices."
```

```text
  find_products({"text":"mug"}) -> {"result": [{"code": "MUG-350", "name": "LeLe mug", "price": "12.50 EUR", "stock": 14}, {"code": "MUG-355", "name": "Metal mug", "price": "14.00 EUR",
answer: Yes, we have mugs! Here are the prices:

*   **LeLe mug (MUG-350):** €12.50
*   **Metal mug (MUG-355):** €14.00
stopped by: answer, 2 steps, 1063 tokens
```

The tests connect to the same server without starting a program: `remote_tools(catalog_server.server)` receives the server object. It is fast, and
one other test starts the real program, to check that the connection works too.

## Common mistakes

- **Giving the agent every tool of every server.** More tools mean more definitions in each step, more confusion, and more ways to do damage.
- **No limit for a slow server.** The limit of seconds is checked between steps, and does not interrupt a call that never returns.
- **Thinking that MCP makes a tool safe.** It standardizes how to call it, and nothing about what it does.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--an-mcp-client).

## Further reading

- [OWASP: MCP Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html)
