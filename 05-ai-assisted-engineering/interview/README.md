# Interview preparation — AI-assisted engineering

Ten questions about working with coding agents, from junior to senior roles. For each one: what a good answer shows, a common wrong answer, and likely
follow-ups.

Answer out loud before you read, and use an example from your own work. Interviewers ask these questions to find out how you check things, not which tool
you like.

| # | Question | Level |
| --- | --- | --- |
| 1 | [How you use AI](#1-how-do-you-use-ai-when-you-write-code) | 00–02 |
| 2 | [Access](#2-what-can-go-wrong-when-a-coding-agent-runs-on-your-laptop) | 00 |
| 3 | [Private code](#3-can-we-use-a-coding-agent-with-our-private-code) | 00 |
| 4 | [Instructions](#4-what-do-you-write-in-agentsmd) | 01 |
| 5 | [Tasks](#5-how-do-you-describe-a-task-for-an-agent) | 01 |
| 6 | [Review](#6-how-do-you-review-a-change-that-an-agent-wrote) | 02 |
| 7 | [Green tests](#7-the-agent-says-that-all-tests-pass-is-that-enough) | 02 |
| 8 | [Limits](#8-when-do-you-not-use-ai) | 00–02 |
| 9 | [Responsibility](#9-an-ai-written-change-caused-an-incident-who-is-responsible) | 02 |
| 10 | [Productivity](#10-the-director-asks-if-the-coding-agents-make-us-faster-what-do-you-say) | 02 |

## 1. How do you use AI when you write code?

**A good answer:** one concrete example, with the check. "I gave it the rules and the test cases for an import, it wrote the first version, and I found that it
ignored empty lines, because I had a test for that." It says what the AI did, what you decided, and how you knew that the result was right.

**Common wrong answer:** "I use it for everything, I am three times faster." Or: "I never use it, it makes mistakes." Neither says how you check.

**Follow-ups:** Tell me about a time when it was wrong. (Have one ready.) What do you still do yourself? (The decisions, and the last review.)

## 2. What can go wrong when a coding agent runs on your laptop?

**A good answer:** its commands have my rights. It reads text that others wrote, so an issue or a package can contain instructions. If it can also reach
credentials and the network, the text can steal them. I take away one of the three: a sandbox with only the project folder, only the addresses that are
needed, and no production credentials.

**Common wrong answer:** "It asks me before each command." After fifty questions, people press "yes".

**Follow-ups:** Why is a list of forbidden commands weak? (There are many ways to write the same command. Limit the files and the network.) What about a
repository that you do not know? (It can bring settings and tools for the agent. Look at them before you trust the folder.)

## 3. Can we use a coding agent with our private code?

**A good answer:** it depends on facts that I can find: what is sent, where, for how long, if it is used for training, and if our contract says so. The rules
of a personal and a company plan can be different. Then the company decides, not each developer. If nothing may leave, a local model is possible, with
less quality.

**Common wrong answer:** "Yes, everybody does it." Or: "No, they train on our code." Both are guesses.

**Follow-ups:** What must never be in a prompt? (Credentials, and personal data of customers.) How do you prevent it? (They are not in the repository, and not on the
computer where the agent runs.)

## 4. What do you write in `AGENTS.md`?

**A good answer:** what a good new colleague would get wrong: the exact test command, rules that the code does not show, what needs a question first. Short,
because it is read in every session. What a tool can check goes to CI. I check it like code, because a wrong path sends the agent in the wrong direction.

**Common wrong answer:** "That it is a senior engineer who writes clean code." Or a long description of the folders that the agent wrote itself.

**Follow-ups:** Does the file help? (The studies do not agree: not clearly more solved tasks, but less time in one of them. I would measure it here.) Is it a
protection? (No. It is text. A protected branch is a protection.)

## 5. How do you describe a task for an agent?

**A good answer:** the goal with its reason, the rules, above all at the limits, what must not change, and criteria that we can both run. Small enough for one
review. If it is big, I ask for a plan first. In this topic, a small model passed 0 of 7 checks with a vague task and 3 to 6 with a clear one, and the checks
showed that no attempt was right.

**Common wrong answer:** a trick for the prompt, such as "take a deep breath".

**Follow-ups:** It fails for the second time. What now? (I look for the gap in my task, and start again in a new session.) What do you not write? (How to do it,
if it does not matter.)

## 6. How do you review a change that an agent wrote?

**A good answer:** request first, then the tests that changed, then removed lines, then the new code, and the description last. I run the old tests against the
new code. I look for errors that disappear in a broad `except`, decisions that nobody mentioned, and work that nobody asked for. Each comment has an example that
shows the problem.

**Common wrong answer:** "The same way as always." It is nearly true, but good style no longer tells you that somebody was careful.

**Follow-ups:** The change has 1,500 lines. (I send it back to be split.) Can another model review it? (Yes, before me. It does not replace me.)

## 7. The agent says that all tests pass. Is that enough?

**A good answer:** no. Who wrote the tests, and can they fail? If the same model wrote both, they share the same mistake. I check if old tests changed, write the
expected values from the request, and break the code to see if a test notices. In the challenge of this topic, six green tests found zero of six defects.

**Common wrong answer:** "Yes, if the coverage is above 80%." Coverage counts lines that ran, not results that were checked.

**Follow-ups:** What does breaking the code not find? (A rule that is missing. There is nothing to break.) Is 100% a goal? (No. Some changes make no
difference for the program.)

## 8. When do you not use AI?

**A good answer:** when I cannot check the result, or when checking costs more than writing. When I need to learn the thing myself. When the rules of the company or
the customer do not allow it. And I do not let it do a step that cannot be undone, such as a migration in production, without a person.

**Common wrong answer:** "For important code." Then the question is what you do with the code that is not important, and who decides that.

**Follow-ups:** How does a junior still learn? (Explain the change in the review without the tool. Write some things first, and compare.) Would you use it for
authentication? (For parts, with known libraries, tests from the requirements, and a person who knows the subject in the review.)

## 9. An AI-written change caused an incident. Who is responsible?

**A good answer:** the team, as for each change. A person merged it. The review after the incident does not ask for a guilty one, and "the AI did it" is not a cause.
It asks which check was missing: the task, a test, the review, a slow rollout. Then we add that one.

**Common wrong answer:** "The tool", or "the person who wrote the prompt".

**Follow-ups:** Should we mark AI-written changes? (Follow the rule of the project. A mark can help to measure. It does not change the review.) What if people approve without
reading? (Look at the size of the changes and the number for each person. It is usually a problem of the process.)

## 10. The director asks if the coding agents make us faster. What do you say?

**A good answer:** what we know and what we do not. Lines and the number of pull requests go up, and say little. I would compare the time from the start of a task to production,
together with failed changes and the time for reviews, for similar tasks with and without an agent, over some weeks. How fast people **feel** is
not a measurement. I would also say what it costs.

**Common wrong answer:** "Yes, 40% of our code is written by AI." That is an amount, not a result.

**Follow-ups:** What if the code is faster and the reviews are slower? (Then the review is the limit. Smaller changes and better checks before it help more than
more code.) Would you compare people? (No. They would optimize the number.)
