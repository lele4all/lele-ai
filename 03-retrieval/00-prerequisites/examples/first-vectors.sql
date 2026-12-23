-- Three products as points with two numbers: how much each one is "for drinking" and "for wearing".
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TEMPORARY TABLE products (name text, position vector(2));
INSERT INTO products VALUES
    ('mug',    '[0.9, 0.1]'),
    ('bottle', '[0.8, 0.3]'),
    ('hoodie', '[0.1, 0.9]');

-- Which products are closest to a glass, at [1.0, 0.1]? <=> is the cosine distance: 0 means the same direction.
SELECT name, round((position <=> '[1.0, 0.1]')::numeric, 3) AS distance
FROM products
ORDER BY position <=> '[1.0, 0.1]';

-- A vector of another size does not fit in the column.
INSERT INTO products VALUES ('sticker', '[0.2, 0.2, 0.9]');
