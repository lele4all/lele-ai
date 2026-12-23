# Interview preparation — Retrieval

Ten questions about systems that answer from documents, from junior to senior roles. For each one: what a good answer shows, a common wrong
answer, and likely follow-ups.

Answer out loud before you read. Interviewers want to hear how you find out which part failed, not a list of databases.

| # | Question | Level |
| --- | --- | --- |
| 1 | [What is RAG?](#1-what-is-rag-and-why-not-put-all-the-documents-in-the-prompt) | 01 |
| 2 | [Embeddings](#2-what-is-an-embedding) | 01 |
| 3 | [Splitting documents](#3-how-do-you-split-documents-into-chunks) | 01 |
| 4 | [Choosing a database](#4-do-you-need-a-vector-database) | 00–01 |
| 5 | [Citations](#5-the-answer-has-a-citation-can-the-user-trust-it) | 01 |
| 6 | [A wrong answer](#6-the-assistant-gives-a-wrong-answer-how-do-you-find-the-cause) | 02 |
| 7 | [Hybrid search](#7-when-would-you-add-keyword-search-to-vector-search) | 02 |
| 8 | [No evidence](#8-how-do-you-make-the-assistant-say-i-dont-know) | 02 |
| 9 | [Permissions](#9-each-user-may-read-different-documents-how-do-you-design-the-search) | 02 |
| 10 | [Changing the embedding model](#10-how-do-you-change-the-embedding-model-in-production) | 02 |

## 1. What is RAG, and why not put all the documents in the prompt?

**A good answer:** search the documents for the parts that matter to the question, and send only those to the model with the question. The model
then answers from text that you control and can update without training, and you can show the source. Sending everything costs more, is slower,
may not fit, and makes the right part harder to find. For a few pages, sending everything can be the right choice: it is simpler.

**Common wrong answer:** "RAG trains the model with our documents." The model does not change. Only the message does.

**Follow-ups:** Does RAG stop invented answers? (It reduces them. The search can fail, and the model can still add things.) When is it the wrong
tool? (For calculations or totals, such as "how many orders last month". That is a database query.)

## 2. What is an embedding?

**A good answer:** a list of numbers that represents a text, so that texts with a similar meaning are close. It allows a search to find
"refund" for "cash back". It is good for ordering results by subject. It does not say if a text answers the question or if it is true.

**Common wrong answer:** "A similarity of 0.8 means 80% correct." The number has no such meaning, and changes with the model.

**Follow-ups:** What do embeddings do badly? (Codes, exact names, numbers, and "not".) Why must questions and documents use the same model?
(Each model has its own space.)

## 3. How do you split documents into chunks?

**A good answer:** by the structure of the document, so that each chunk has one subject and makes sense alone, with its title and heading. Then I
measure: in one lesson, splitting by section found 92% and by a fixed size of 150 characters 83%, with the same model. Tables, code, and long
sections need their own treatment.

**Common wrong answer:** "500 tokens with an overlap of 50." It can be a start, but it is not a reason.

**Follow-ups:** What is the overlap for? (To keep a sentence that a cut would divide.) How do you compare two splits fairly? (With questions whose
evidence is a sentence and not a chunk, and with a similar amount of text.)

## 4. Do you need a vector database?

**A good answer:** often not. PostgreSQL with pgvector keeps vectors next to the data, with the same transactions, backups, and permissions. With
few rows, it compares all of them exactly. With many, an index such as HNSW is faster and can miss some results. I would consider another
system when measurements show that size, speed, or filters need it.

**Common wrong answer:** "Yes, normal databases cannot search vectors."

**Follow-ups:** What does an approximate index change in your tests? (Recall now depends on the index, so compare it with the exact search.) What
do you lose with a second database? (Two systems to keep in agreement.)

## 5. The answer has a citation. Can the user trust it?

**A good answer:** not only because of it. The model can cite a source that exists and does not say that. So the code checks that the source is
one we sent, and I ask for a quote that the code looks for in the text. Even a real quote can answer another question, so I also measure answers
with a dataset.

**Common wrong answer:** "Yes, that is the advantage of RAG."

**Follow-ups:** Why not let the model write the link? (It can invent one that looks right.) What if the source itself is old? (The citation is then
correct and the answer wrong. Documents need an owner and an update process.)

## 6. The assistant gives a wrong answer. How do you find the cause?

**A good answer:** first I look at what the search returned. If the right text is not there, the model had no chance: I check the split, the
words of the question, and whether the document exists at all. If the text is there, I look at the prompt, the number of chunks, and the model. I
add the question to the dataset, so that I can measure the repair and keep it repaired.

**Common wrong answer:** "Improve the prompt."

**Follow-ups:** Which numbers would you follow? (Recall for the search; correct, wrong, and refused for the answers.) How do you see this in
production? (Save the ids of the chunks with each answer, and take care with personal data.)

## 7. When would you add keyword search to vector search?

**A good answer:** when users write exact things: codes, names, versions. I would measure by kind of question. In one lesson, keyword search found
100% of the codes and 12% of the questions with other words. The combination was better in total, and put the right text in first place less
often for some questions. If users write recognizable codes, a direct rule for them can be better.

**Common wrong answer:** "Always. Hybrid is better."

**Follow-ups:** How do you merge the results? (By position, with reciprocal rank fusion, because the scores have different scales.) What about other
languages? (Text search needs the configuration of the language; many embedding models work with several.)

## 8. How do you make the assistant say "I don't know"?

**A good answer:** in layers. The prompt allows it. The code demands evidence: a quote that is really in the sources. And the dataset has questions
without an answer, so that I can measure it. A similarity limit alone is weak: "How heavy is the bottle?" is very similar to a text about the
bottle that does not give the weight.

**Common wrong answer:** "Refuse when the similarity is below 0.7."

**Follow-ups:** What is the price? (Some good answers are refused too. Decide which mistake costs more.) What does the user see? (A next step, such as
a person to contact.)

## 9. Each user may read different documents. How do you design the search?

**A good answer:** the permission is a condition in the query, with the identity from the session, before the model sees any text. What the model
never receives, it cannot reveal. I store the permission next to each chunk and update both together. And I test it: a user without access asks
for the content of a private document.

**Common wrong answer:** "Tell the model which documents the user may see." An instruction is not access control.

**Follow-ups:** Why not filter after the search? (The first results can all be forbidden, and nothing is left.) What about a cache of answers? (The key
must include the permissions.)

## 10. How do you change the embedding model in production?

**A good answer:** vectors of two models cannot be mixed. I create a second column or table, calculate all the vectors again, and compare both with
the same questions, by kind. Then I change the search and the question embedding together, with a way back, and delete the old vectors later.
I also check the size of the vector, the cost, and any limit that I had set on the similarity.

**Common wrong answer:** "Change the name of the model. The size is the same, so it works." It gives no error, and nonsense results.

**Follow-ups:** What do you do with documents that change in the meantime? (Write both versions until the change is complete.) How do you decide
if it was worth it? (Recall and position with your own questions, not a public ranking.)
