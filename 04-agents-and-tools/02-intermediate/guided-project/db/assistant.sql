-- The data of the assistant. PostgreSQL runs this file once, when the volume is empty.
CREATE EXTENSION vector;

-- 1024 is the size of the vectors of qwen3-embedding:0.6b.
CREATE TABLE passages (
    id text PRIMARY KEY,
    content text NOT NULL,
    embedding vector(1024) NOT NULL,
    words tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED
);

-- What the model proposes. "question" comes from the customer, and "subject" and "summary" from the model.
CREATE TABLE drafts (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    question text NOT NULL,
    subject text NOT NULL,
    summary text NOT NULL,
    status text NOT NULL DEFAULT 'waiting' CHECK (status IN ('waiting', 'approved', 'rejected')),
    created_at timestamptz NOT NULL DEFAULT now(),
    decided_by text,
    decided_at timestamptz
);

-- What the support team works on. UNIQUE: one draft can never become two tickets.
CREATE TABLE tickets (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    draft_id bigint NOT NULL UNIQUE REFERENCES drafts,
    subject text NOT NULL,
    summary text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);
