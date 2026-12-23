# Interview preparation — Agents and tools

Ten questions about agents, from junior to senior roles. For each one: what a good answer shows, a common wrong answer, and likely follow-ups.

Answer out loud before you read. Interviewers want to hear what the code allows, not how well you write prompts.

| # | Question | Level |
| --- | --- | --- |
| 1 | [What is an agent?](#1-what-is-an-agent-and-when-do-you-not-need-one) | 01 |
| 2 | [How a tool call works](#2-what-happens-when-a-model-calls-a-tool) | 00–01 |
| 3 | [Tool design](#3-the-agent-often-uses-the-wrong-tool-what-do-you-do) | 01 |
| 4 | [Errors](#4-what-should-a-tool-return-when-it-fails) | 01 |
| 5 | [Limits](#5-how-do-you-stop-an-agent-from-running-forever) | 01 |
| 6 | [MCP](#6-what-is-mcp-and-when-would-you-use-it) | 02 |
| 7 | [Prompt injection](#7-what-is-indirect-prompt-injection-and-how-do-you-protect-an-agent) | 02 |
| 8 | [Approval](#8-how-do-you-design-the-approval-of-a-refund-that-an-agent-proposes) | 02 |
| 9 | [Testing](#9-how-do-you-test-an-agent) | 01–02 |
| 10 | [A design question](#10-an-agent-should-read-support-emails-and-answer-them-what-do-you-say) | 02 |

## 1. What is an agent, and when do you not need one?

**A good answer:** a loop in which a model chooses the next step. It asks for a tool, the code runs it, the result goes back, and it repeats until
the model answers or a limit stops it. It fits when the steps are different for each request and not known before. If they are always the same,
normal code that calls the model once or twice is cheaper, faster, and easier to test.

**Common wrong answer:** "An agent is a model that thinks for itself." The model only writes text. The loop and the tools are your program.

**Follow-ups:** Why does the cost of an agent grow faster than its number of steps? (Every step sends all the messages before it again.) What does a
framework add? (Ready parts such as storage and tracing. The loop itself is short.)

## 2. What happens when a model calls a tool?

**A good answer:** the model does not call anything. It returns a message with the name of a tool and arguments as JSON. My code validates them,
decides if the call is allowed, runs the function, and sends the result back with the id of the request. One message can have several requests.

**Common wrong answer:** "The model executes the function on the server."

**Follow-ups:** Can the arguments be wrong? (Yes. They are untrusted input, like a form.) Where does the identity of the user come from? (From the
login. Never from an argument.)

## 3. The agent often uses the wrong tool. What do you do?

**A good answer:** read the calls of the failures first. Then look at what the model sees: names, descriptions, arguments, and results. Fewer tools
with clear names usually help more than a longer prompt. Measure before and after with the same questions. In this topic, the same data with clear
tools went from 2 to 11 correct answers of 12, with the same model.

**Common wrong answer:** "Use a larger model." It can help, and hides the bad design for a higher price.

**Follow-ups:** When do you join two tools? (When they are always used together.) How many tools are too many? (Measure. Each definition is sent in
every step, and similar ones are confused.)

## 4. What should a tool return when it fails?

**A good answer:** it depends on who can solve it. If the model can, say what was wrong and what is possible, such as the valid order numbers. If it
cannot, write the details to the log, and tell the model only that the tool failed and not to repeat it. The text must not reveal data of others:
"does not exist" and "is not yours" look the same.

**Common wrong answer:** "Raise the exception." The run ends, or the stack trace goes into the context of the model.

**Follow-ups:** What if the model repeats the same call? (Detect the repetition and say so, and keep a limit of steps.)

## 5. How do you stop an agent from running forever?

**A good answer:** with limits in the code: steps, time, and tokens, checked in the loop. When one is reached, the user gets a useful message, and the
log says which limit it was. I choose the numbers from normal runs, and also limit the use of each customer for each day.

**Common wrong answer:** "I tell it in the prompt to use at most five steps."

**Follow-ups:** Can the agent go over the limit? (Yes, by one step, if you check between steps. Also give each request a timeout.) Many runs stop at the
limit: do you raise it? (First read them. Usually a tool is failing.)

## 6. What is MCP, and when would you use it?

**A good answer:** an open protocol to offer tools and data to applications with models. The server lists its tools with schemas, and the client in
my application calls them. I would use it when several applications need the same tools, or when another team owns them. For functions of one
application, it only adds a process. It does not make a tool safe, so I use a list of allowed tools and treat descriptions and results as untrusted.

**Common wrong answer:** "Models need MCP to use tools." Tool calls work without it, and the model never sees the protocol.

**Follow-ups:** What is the risk of installing a server from the internet? (A local one is a program with my permissions.) What changes when it is remote?
(Authorization, and who may see which data.)

## 7. What is indirect prompt injection, and how do you protect an agent?

**A good answer:** an instruction hidden in data that the agent reads, such as an email or a review. The model cannot separate data from
instructions with certainty, so I assume that it will be persuaded, and limit what it can do: no tool that it does not need, checks in the code with
facts that the attacker cannot write, and a person for important actions. I look for three things together: private data or an action, text from
strangers, and a way out to the attacker. Removing one stops the attack.

**Common wrong answer:** "I add to the prompt that it must ignore instructions in documents." In this topic, the attacks that worked without the warning
also worked with it.

**Follow-ups:** Your tests with twenty attacks all failed. Is it safe? (No. That shows the behavior of the model with twenty texts, not what the code
allows.) Is SQL injection the same problem? (Similar, but parameters separate data from code there. Models have nothing that is as reliable.)

## 8. How do you design the approval of a refund that an agent proposes?

**A good answer:** the agent has a tool that creates a draft, and no tool that pays. The person sees the exact amount, order, and customer from the
draft. The approval is for that draft only, works once, and expires. When it is approved, my code checks the rules again, because the order can have
changed, then pays, and records who approved it. Small and reversible actions need no approval, so people keep reading the others.

**Common wrong answer:** "The tool has a parameter `confirmed`, and the agent asks the user first." The model fills in the parameter.

**Follow-ups:** People approve everything without reading. What now? (Ask less often, show what is unusual, and measure how often they reject.) Two
people approve at the same moment? (Change the status in one database statement that checks the old one.)

## 9. How do you test an agent?

**A good answer:** in two parts. The code, meaning the loop, the limits, the tools, and the permissions, with a script in place of the model. This is
fast and always gives the same result, and the script can play a model that obeys an attacker. Then the behavior, with a dataset of questions and the
real model, several runs, and a score. I check the result and which tools were used, not the exact text or one exact order of calls.

**Common wrong answer:** "It cannot be tested because the answers change."

**Follow-ups:** What do you keep from production? (The calls, the results, the tokens, and the reason why it stopped, without personal data.) What blocks a
merge? (The tests without a model.)

## 10. An agent should read support emails and answer them. What do you say?

**A good answer:** it has the three ingredients: text from strangers, customer data, and a way to send it out. I would start with an agent that reads an
email and writes a **draft** for a person, with only the data of the customer who wrote, identified by the system and not by the text. Then I would
measure how often people change the drafts. Later, simple cases could be sent without a person, with fixed templates and only to the address of that
customer.

**Common wrong answer:** a diagram with many agents that check each other, and no word about what a hostile email can do.

**Follow-ups:** Your manager wants it fully automatic next month. (Show one attack in a demonstration, and propose the smaller version with a date and a
number that decides the next step.) How do you know who wrote the email? (The sender of an email can be false. Ask for a login before you show
private data.)
