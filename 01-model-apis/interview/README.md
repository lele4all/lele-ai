# Interview preparation — Model APIs

Ten questions about building software on language models, from junior to senior roles. For each one: what a good answer shows, a
common wrong answer, and likely follow-ups.

Answer out loud before you read. Interviewers want to hear how you handle a component that is sometimes wrong, not the names of models.

| # | Question | Level |
| --- | --- | --- |
| 1 | [Does the model remember the conversation?](#1-does-the-model-remember-the-conversation) | 01 |
| 2 | [What is a token, and why do you care?](#2-what-is-a-token-and-why-do-you-care) | 01 |
| 3 | [The context window](#3-what-happens-when-the-input-does-not-fit-in-the-context-window) | 01 |
| 4 | [Temperature 0](#4-does-temperature-0-make-the-model-reliable) | 01 |
| 5 | [The bill doubled](#5-the-monthly-bill-for-an-ai-feature-doubled-what-do-you-check) | 01 |
| 6 | [Structured output](#6-the-model-returns-json-that-matches-the-schema-is-it-safe-to-use) | 02 |
| 7 | [Tool calls](#7-explain-a-tool-call-who-runs-the-function) | 02 |
| 8 | [Authorization](#8-how-do-you-stop-a-user-from-reading-another-customers-data-through-the-assistant) | 02 |
| 9 | [Slow and failed calls](#9-how-do-you-make-a-model-call-reliable) | 02 |
| 10 | [Changing provider](#10-how-would-you-avoid-depending-on-one-provider) | 02 |

## 1. Does the model remember the conversation?

**A good answer:** no. Each call is independent, and the client sends the history again in `messages`. So the application owns the
memory: it decides what to keep, shorten, or remove. The input also grows on each turn, which costs time and money.

**Common wrong answer:** "Yes, it learns from what users tell it." The model does not change when you call it. A provider may store or use
the data under its terms, which is a separate question about privacy.

**Follow-ups:** What do you do when the history gets too long? (Keep the recent turns, summarize the old ones, or store facts and look them
up.) What if the user wants something forgotten? (Remove it from your history, and check the provider's retention terms.)

## 2. What is a token, and why do you care?

**A good answer:** a piece of text that the model reads or writes. Tokens decide what fits in the context, how long the answer takes, and
the price. The count depends on the model and on the text: in one measurement, a Portuguese sentence needed 16 tokens and its English
version 7. So measure with real data, from `usage`.

**Common wrong answer:** "A token is a word," or "four characters," used as an exact rule.

**Follow-ups:** Why is output usually more expensive than input? (It is generated one token at a time, while the input can be processed
together.) How would you reduce tokens? (Send less history, retrieve only relevant text, ask for short answers, and measure the quality again.)

## 3. What happens when the input does not fit in the context window?

**A good answer:** it depends on the server, and that is the danger. Some refuse the request. Others remove part of the input without an
error, and the model answers from what is left. Ollama's shared endpoint did that in our test: about 6,000 tokens went in, and the model
received 35. Watch `usage.prompt_tokens`, and set your own limit before the call.

**Common wrong answer:** "Use a model with a larger window." It moves the limit, costs more, and long inputs can still be used badly.

**Follow-ups:** How would you detect this in production? (Compare the expected size with the reported size, and alert on the difference.)

## 4. Does temperature 0 make the model reliable?

**A good answer:** it makes the output more repeatable, not more correct. The most likely answer can be wrong, and then it is wrong every
time. It is not a full guarantee either: a new model or server version can change the output. Reliability comes from validation, from checks
over many examples, and from a safe result when the model fails.

**Common wrong answer:** "Yes, then it is deterministic, so I can test for exact text."

**Follow-ups:** When would you use a higher temperature? (When variety is useful, such as writing.) How do you test a feature whose output
varies? (Rules or scores over several runs, with a threshold.)

## 5. The monthly bill for an AI feature doubled. What do you check?

**A good answer:** separate the factors: number of calls, input tokens, output tokens, and price. Look at them per feature, over time. The usual
causes are a history that grows, longer retrieved documents, a model that now reasons before it answers, retries, or a loop that calls tools.
Then set limits: a maximum output, a maximum number of steps, and a spending limit with an alert.

**Common wrong answer:** "Switch to a cheaper model," before knowing which factor grew.

**Follow-ups:** Which data must you log for this? (Feature, model, tokens in and out, attempts, and duration, without private text.)

## 6. The model returns JSON that matches the schema. Is it safe to use?

**A good answer:** the shape is right, and the content may still be wrong. I check three things: the reply is complete, it matches the schema,
and it follows the business rules, in code. I do not ask for values I already have, such as prices. I also give the model a `null` option, because
without one it invented a quantity in our test, and no later check can find a plausible invention.

**Common wrong answer:** "Yes, with strict mode the output is guaranteed."

**Follow-ups:** What do you do with a rejected reply? (Retry once if it was cut or invalid, then send it to a person.) How do you know how often it
happens? (Count rejections, and review a sample of the accepted ones.)

## 7. Explain a tool call. Who runs the function?

**A good answer:** my program does. I send a list of functions with their arguments. The model may answer with a request to run one. My code
checks the name, the arguments, and the permission, runs it, and sends the result back, and the model writes the answer. The model
never touches the database.

**Common wrong answer:** "The model calls my API."

**Follow-ups:** What if the model does not request a tool when it should? (It may invent data. If the data is always needed, fetch it first
instead of leaving the choice to the model.) How do you stop an endless loop? (Limit steps, time, and cost.)

## 8. How do you stop a user from reading another customer's data through the assistant?

**A good answer:** the permission check is in the function, with the user taken from the session, and never from the model's arguments. The model
can then be persuaded to ask for anything and still gets only what this user may see. The system message can explain the rule, for better
answers, but it is not the protection. The error for a forbidden order is the same as for a missing one, so nobody learns that it exists.

**Common wrong answer:** "I tell the model in the system prompt not to reveal other customers' data."

**Follow-ups:** What changes when the assistant also reads documents or emails? (The text itself can contain instructions: prompt injection. The
same rule helps: limit what the tools can do.)

## 9. How do you make a model call reliable?

**A good answer:** a timeout that fits the user, a few retries only for temporary failures (connection errors, `429`, `5xx`) with backoff and
jitter, and respect for `Retry-After`. No retry for `400` or `401`. I calculate the worst case, which is the timeout times the attempts plus the pauses.
Actions with an effect need an identifier, so a retry does not do them twice. And I decide what the user sees when everything fails.

**Common wrong answer:** "I wrap it in a loop and try until it works."

**Follow-ups:** Your client library already retries. Why does it matter? (Attempts multiply if you add your own.) When does streaming help, and
when not? (It helps people read earlier. A program must wait for the complete reply.)

## 10. How would you avoid depending on one provider?

**A good answer:** start small: address, key, and model name in configuration, and a format that several servers accept. When there is a second
provider or a need for special features, add an interface of our own with one adapter per provider, and let no provider type leave the
adapter. The hard part is not the code. Prompts behave differently in each model, so I need an evaluation set to know that the quality is still good.

**Common wrong answer:** "We use a framework, so we can change with one line." The call may work, and the answers may be worse.

**Follow-ups:** What does your interface cost? (Maintenance, and only the features all adapters share.) When is it not worth it? (A small script, or a
product that needs one provider's special feature.)
