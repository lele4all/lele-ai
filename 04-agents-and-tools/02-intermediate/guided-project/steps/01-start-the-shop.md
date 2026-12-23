# Step 1 — Start the shop, and store the policies

**Goal:** the catalog runs, and a search in the policies finds the right passage.

## Start the containers

```bash
cd 04-agents-and-tools/02-intermediate/guided-project
docker compose up -d --build --wait
```

[`compose.yaml`](../compose.yaml) starts four containers. Look at who can reach what:

| Container | Reached by |
| --- | --- |
| `catalog-db` | Only the catalog. Its network is `internal` |
| `catalog` | Only containers in the network `shop`. It has no published port |
| `catalog-mcp` | Your computer, on `127.0.0.1:8001`. Step 2 is about it |
| `assistant-db` | Your computer, on `127.0.0.1:5434` |

The catalog has `POST /products`, and it has no login. That is fine in a network where only trusted services live, and it is the reason to keep it
away from the assistant.

If you cannot download the catalog image, build it from its source:

```bash
git clone https://github.com/lele4all/lele-docker.git ~/lele-docker
docker build -t lele-shop-catalog:local ~/lele-docker/04-docker-compose/02-intermediate/guided-project/catalog-service
export CATALOG_IMAGE=lele-shop-catalog:local
docker compose up -d --build --wait
```

## Store the policies

[`settings.sh`](../settings.sh) sets the addresses, and creates a new staff key for this terminal. Nothing secret is in a file.

```bash
source ../../../models/ollama.sh
source settings.sh
python -m assistant.policies
```

```text
stored 48 passages
```

[`policies.py`](../assistant/policies.py) is the search of `03-retrieval` in one file: one passage for each section, a search by meaning, a search by
words, and one SQL query that merges both.

## One fact, one source

`03-retrieval` stored 53 passages from the same documents. Five are missing here, because `products.md` is left out. Compare:

| Source | Price of the LeLe mug |
| --- | --- |
| `products.md` | 12.50 EUR |
| The catalog service | 12.90 |

Both were right on some day. If the assistant can read both, sometimes it will answer with the old one, and it will sound sure. You could write "the
catalog wins" in the prompt, and hope. It is better to remove the second source.

## Check

```bash
docker compose ps
docker compose exec assistant-db psql -U assistant -d assistant -c "SELECT id FROM passages WHERE id LIKE 'warranty%'"
```

All four containers are healthy, and the query shows the two sections of the warranty.

Next: [Offer the catalog to a model](02-the-catalog-over-mcp.md)
