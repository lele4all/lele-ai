# PostgreSQL with pgvector

A search by meaning compares lists of numbers. You do not need a special database for that: [pgvector](https://github.com/pgvector/pgvector)
adds a vector type to PostgreSQL, next to the tables, transactions, and backups you already know.

## Learning objectives

- Run the database of this topic and check that it is healthy.
- Order rows by the distance between two vectors.

## Explanation

[`compose.yaml`](../compose.yaml) describes the database:

| Setting | Why |
| --- | --- |
| `pgvector/pgvector:1.0.0-pg18@sha256:...` | PostgreSQL 18 with the extension already installed, at a fixed version |
| `127.0.0.1:5433:5432` | Only your computer can connect. Port 5433 leaves 5432 free for another PostgreSQL |
| `mem_limit: 256m` | The model needs the memory more than this small database does |
| `volumes` | The data stays when the container is removed |

The password is in the file, because the database holds only example documents and accepts no connection from outside. Never do this with real
data.

[`database.sh`](../database.sh) sets `DATABASE_URL`, so the address is not in the code. It is the same idea as the model profiles.

## Example

From the root of the repository:

```bash
docker compose -f 03-retrieval/compose.yaml up -d --wait
source 03-retrieval/database.sh
pip install -r models/requirements.txt
```

`--wait` returns when the health check passes. Then run [`first-vectors.sql`](examples/first-vectors.sql):

```bash
docker compose -f 03-retrieval/compose.yaml exec -T db \
  psql -U learner -d retrieval < 03-retrieval/00-prerequisites/examples/first-vectors.sql
```

It gives each product two numbers, "for drinking" and "for wearing", and asks which products are close to a glass, at `[1.0, 0.1]`:

```sql
CREATE TEMPORARY TABLE products (name text, position vector(2));

SELECT name, round((position <=> '[1.0, 0.1]')::numeric, 3) AS distance
FROM products
ORDER BY position <=> '[1.0, 0.1]';
```

```text
  name  | distance
--------+----------
 mug    |    0.000
 bottle |    0.033
 hoodie |    0.791
(3 rows)

ERROR:  expected 2 dimensions, not 3
```

- `vector(2)` is a column of two numbers. Each number is a **dimension**. The embedding model of the next level gives 1,024.
- `<=>` is the **cosine distance**. It compares directions: 0 is the same direction, and a larger number is less similar.
- The mug is at 0.000 and not at the same place as the glass. The value is rounded, and the directions are almost equal.
- The error is on purpose. The script tries to insert three numbers, and the column accepts two. A vector from another model does not fit, and
  that protects you.

When you finish studying:

```bash
docker compose -f 03-retrieval/compose.yaml stop      # keeps the data
docker compose -f 03-retrieval/compose.yaml down -v   # removes the container and the data
```

## Common mistakes

- **Publishing the port as `5433:5432`.** Without `127.0.0.1`, other computers in your network could connect.
- **Ordering by distance, descending.** The closest rows have the smallest distance.
- **Confusing distance with similarity.** With `<=>`, similarity is `1 - distance`.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--postgresql-with-pgvector).

## Further reading

- [pgvector: documentation](https://github.com/pgvector/pgvector)
