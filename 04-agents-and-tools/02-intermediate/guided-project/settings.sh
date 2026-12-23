# Addresses for the assistant. Use: source settings.sh, after models/ollama.sh.
export DATABASE_URL=postgresql://assistant:local@127.0.0.1:5434/assistant
export CATALOG_MCP_URL=http://127.0.0.1:8001/mcp
# The key of the shop staff. A new one for each terminal, unless you set it before.
export STAFF_KEY="${STAFF_KEY:-$(python3 -c 'import secrets; print(secrets.token_urlsafe(24))')}"
