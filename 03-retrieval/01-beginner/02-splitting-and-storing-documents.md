# Splitting and storing documents

A search returns pieces of documents, called **chunks**. How you cut them decides what the search can find, more than most people expect.

## Learning objectives

- Split documents so that each chunk makes sense alone.
- Store chunks with their vectors, and search them with SQL.

## Explanation

One vector has to represent the whole chunk:

| Chunk | Problem |
| --- | --- |
| Too large | It has many subjects, so its vector is an average of all of them. It also fills the context of the chat model |
| Too small | It loses its meaning. "It costs 9.90" does not say what costs 9.90 |
| Cut in the wrong place | Half of a rule is in one chunk and half in another |

[`chunks.py`](../examples/chunks.py) has two ways to split. `by_size` cuts every 150 characters. `by_section` follows the headings that the
author wrote, and puts the title and the heading in front of the text:

```bash
cd 03-retrieval/examples
python chunks.py
```

```text
section: 53 chunks. Two of them:
--- shipping#standard-shipping
Shipping: Standard shipping
Standard shipping takes 5 business days and costs 4.90. It is free for orders of 50.00 or more.
--- shipping#express-shipping
Shipping: Express shipping
Express shipping takes 2 business days and always costs 9.90. Orders placed before 12:00 leave the warehouse on the same day.

size: 45 chunks. Two of them:
--- shipping#2
t is free for orders of 50.00 or more.

## Express shipping

Express shipping takes 2 business days and always costs 9.90. Orders placed before 12:00
--- shipping#3
leave the warehouse on the same day.

## Tracking

The customer receives an email with a tracking number when the package leaves the warehouse.

## No
```

Read `shipping#2` as if you knew nothing else. "t is free for orders of 50.00 or more" now seems to belong to express shipping. A model that
receives this chunk can give a wrong answer, and the mistake is not the model's.

Each chunk also has an **id** that a person can follow: `shipping#express-shipping` is a file and a section. The next lesson uses it as the
source of an answer.

### The table

[`store.py`](../examples/store.py) creates one table:

```sql
CREATE TABLE chunks (
    id text PRIMARY KEY,
    content text NOT NULL,
    embedding vector(1024) NOT NULL,
    words tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED
);
```

Keep the text next to its vector. You cannot turn a vector back into the text. The column `words` is for the search by keywords in level 02.

Everything happens in one transaction, so a question never finds half of the old documents and half of the new ones.

## Example

```bash
python store.py section
python search.py "When do I get my cash back?"
```

```text
stored 53 chunks, split by section
0.571  refunds#when-the-money-arrives
       Refunds: When the money arrives The shop refunds the money within 7 business days after the item reaches the w
0.518  returns#items-that-cannot-be-returned
       Returns: Items that cannot be returned Opened sticker packs and personalized items cannot be returned, unless
0.505  returns#return-period
       Returns: Return period Customers can return an item within 30 days of delivery. The item must be unused and in
```

The search is one query. It orders by distance and takes the first three:

```sql
SELECT id, content, 1 - (embedding <=> %(v)s::vector) FROM chunks ORDER BY embedding <=> %(v)s::vector, id LIMIT %(n)s
```

PostgreSQL compares the question with **every** chunk here. This is exact, and with 53 chunks it takes about a millisecond. For very large
tables, pgvector has indexes such as HNSW, which are faster and can miss some results. Do not add one before you need it.

## Common mistakes

- **Splitting by size because it is easy.** Use the structure of the document when it has one: headings, questions, articles of a contract.
- **Losing the title.** "The item must be unused" needs the word "Returns" next to it.
- **Adding new chunks without deleting the old ones.** The search then finds a policy that is no longer valid.
- **Storing documents that not everybody may read in one table.** The search must filter by permission in the SQL, before the model sees
  anything.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--splitting-and-storing-documents).

## Further reading

- [pgvector: indexing](https://github.com/pgvector/pgvector#indexing)
