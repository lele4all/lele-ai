# Choosing a coding agent: access, privacy, and cost

Comparisons of coding agents talk about how good the code is. That changes every few months. What the agent can reach, where your code goes, and how
you pay are better questions, because you can answer them today, and a wrong answer can hurt you.

## Learning objectives

- Name the three things that make a coding agent dangerous together.
- See what a program can access when you start it.
- Compare agents with questions that do not get old.

## Explanation

A coding agent is the loop from [`04-agents-and-tools`](../../04-agents-and-tools/01-beginner/README.md), with tools to read files, change them, and run
commands. It works on your computer, or on a machine of the provider.

### Access

On your computer, a command that the agent runs has **your** rights. It can read what you can read, not only the project. Now add the lesson about
[prompt injection](../../04-agents-and-tools/02-intermediate/03-prompt-injection.md): an issue, a web page, or the README of a package can contain
instructions. Three things together let such a text steal something:

1. The agent reads text that you did not write.
2. It can reach something private.
3. It can send data out.

Remove at least one of them. The most common ways:

- **Ask before each action.** It helps, until you press "yes" without reading.
- **A sandbox.** The operating system or a container limits the files and the network. It still works when you are tired.
- **Fewer secrets.** Credentials that can do little, and none for production.

### Privacy

The model of most agents runs at a provider. The agent sends your prompt, and the parts of your files that it decides to read. Read the terms of
**your** plan, because a personal and a company plan of the same product often have different rules about storage and training.
At work, the first question is another one: does your company allow this tool, with this code?

### Cost

| You pay | Good | Watch out for |
| --- | --- | --- |
| A subscription | You know the price | Limits that stop you in the middle of a task |
| Each token | You pay what you use | An agent sends the whole conversation again at every step. Set a spending limit first |
| Nothing, with a local model | Private | Your computer is the limit. The small model of this repository writes a function, not a project |

There are no prices in this lesson, because they would be wrong soon. Look at the page of the provider, and write the date next to what you find.

### The questions

| | Ask |
| --- | --- |
| Access | Where does it run? What can it do without asking? Can I limit files and network, not only commands? |
| Untrusted text | Does it warn before it runs settings, hooks, or tools that come with a repository? |
| Privacy | What is sent? How long is it kept? Is it used for training? Does that depend on the plan? |
| Cost | How do I pay? Can I set a limit? |
| Leaving | Does it read `AGENTS.md`, or only a file of its own? |

## Example

[`access.py`](../examples/access.py) shows what a program can reach when you start it. It prints names and numbers, and never a value:

```bash
cd 05-ai-assisted-engineering/examples
python access.py
```

```text
user                            0
home folder                     /root, 22 entries
places with credentials         .ssh, .aws
variables with a secret name    12
can write in this folder        yes
can send data to the internet   yes
```

This is a rented machine in the cloud that has only this project. Your laptop probably shows more. An agent that runs commands without a sandbox has all of it.

Now the same script in a container:

```bash
python access.py --sandbox
```

```text
user                            10001
home folder                     /, 21 entries
places with credentials         none
variables with a secret name    0
can write in this folder        no
can send data to the internet   no
```

It is still possible to run code there, but there is nothing to steal, and no way to send it. The options of `docker run` are in
[`sandbox.py`](../examples/sandbox.py). The next lessons use it for the code that the model writes.

A real agent needs more than this: at least your project folder, and the address of its model. Give it those two, not everything. No sandbox is
perfect either. A container shares the kernel with your computer, so for code that you believe is hostile, use a virtual machine.

## Common mistakes

- **Choosing by a ranking of models.** The model changes. The access stays.
- **Allowing all commands, because the questions are annoying.** Then the text that the agent reads decides. Use a sandbox first.
- **Opening an unknown repository with an agent.** It can bring its own settings and tools. Look at them before you say that you trust it.
- **Keeping production credentials on the computer where the agent runs.**

## Exercise

Do [the exercise](exercises/README.md).

## Further reading

- [Visual Studio Code: security of agents](https://code.visualstudio.com/docs/agents/security)
- [Claude Code: security](https://code.claude.com/docs/en/security)
- [Docker: running containers](https://docs.docker.com/engine/containers/run/)
