# Exercises — 00 Prerequisites

Try the exercise before you open the solution.

## Exercise 1 — PostgreSQL with pgvector

Lesson: [PostgreSQL with pgvector](../01-postgresql-with-pgvector.md)

Open a session with `docker compose -f 03-retrieval/compose.yaml exec db psql -U learner -d retrieval`, and copy the first two statements of
`first-vectors.sql` into it.

1. Add a scarf at `[0.0, 0.5]` and a jacket at `[0.2, 1.8]`. Which one is closer to the hoodie, at `[0.1, 0.9]`? Guess first.
2. Do the same with `<->`, the straight-line distance. Why does the order change?
3. How would you stop a search from returning the hoodie when somebody looks for a glass?

<details>
<summary>Solution</summary>

- **1.**

  ```sql
  INSERT INTO products VALUES ('scarf', '[0.0, 0.5]'), ('jacket', '[0.2, 1.8]');

  SELECT name, round((position <=> '[0.1, 0.9]')::numeric, 3) AS cosine, round((position <-> '[0.1, 0.9]')::numeric, 3) AS line
  FROM products WHERE name IN ('scarf', 'jacket') ORDER BY cosine;
  ```

  ```text
    name  | cosine | line
  --------+--------+-------
   jacket |  0.000 | 0.906
   scarf  |  0.006 | 0.412
  (2 rows)
  ```

  The jacket. Its numbers are twice those of the hoodie, so it has exactly the same direction.
- **2.** The straight line also counts the length of the vectors, and the jacket is far away. Many embedding models return vectors of length 1,
  and then both distances give the same order. Use the one that the maker of the model recommends.
- **3.** With a limit, such as `WHERE position <=> '[1.0, 0.1]' < 0.5`. It works in this example. Level 02 shows why one limit is often not
  enough with real text.

</details>
