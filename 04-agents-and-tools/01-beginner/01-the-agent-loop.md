# The agent loop, by hand

"How much did the product of my order 1042 cost?" No single tool can answer. One gives the product of the order, and another gives its price, and
nobody knows the code of the product before the first answer arrives. The model must take a step, look, and decide the next one. That is an agent.

## Learning objectives

- Write the loop: ask the model, run the tools, return the results, repeat.
- Follow the messages of one run.
- Say when you do not need an agent.

## Explanation

The loop in [`agent.py`](../examples/agent.py), without the limits:

```python
while True:
    message, tokens = send(messages, definitions)
    requests = message.get("tool_calls") or []
    if not requests:
        return message["content"]
    messages.append(message)
    for request in requests:
        result = run_tool(tools, request["function"]["name"], request["function"]["arguments"])
        messages.append({"role": "tool", "tool_call_id": request["id"], "content": json.dumps(result)})
```

- The model has no memory. Each step sends **all** the messages again, with the new results at the end.
- The message of the model goes back too, and each request gets a result with the same id.
- The loop ends when the model writes text instead of a request. Nothing says that the text is right.

`run_tool` never raises an exception. An unknown tool, a wrong argument, and a broken tool all become a result that the model can read.

### Who the customer is

The tools come from `tools_for("ana")` in [`shop_tools.py`](../examples/shop_tools.py). The name comes from the login. It is not an argument, so
the model cannot send another one, and a customer cannot get the orders of somebody else by asking nicely.

### When you do not need an agent

| The steps are | Use |
| --- | --- |
| Always the same | Normal code that calls the model once or twice |
| One lookup, and then an answer | One tool call |
| Different for each question, and not known before | An agent |

An agent costs more calls, takes longer, and is harder to test. Choose it only for the last row.

## Example

```bash
cd 04-agents-and-tools/examples
python agent.py "How much did the product of my order 1042 cost?"
```

```text
  get_order({"order_id":1042}) -> {"product_code": "HOO-100", "status": "shipped"}
  search_products({"text":"HOO-100"}) -> [{"code": "HOO-100", "name": "LeLe hoodie", "price": "39.90 EUR", "stock": 5}]
answer: The product in your order (code: HOO-100) is the LeLe hoodie, which costs 39.90 EUR.
stopped by: answer, 3 steps, 2057 tokens
```

Nobody wrote "first the order, then the product". The model took the code from the first result and used it in the second request.

Look at the answer again, though. It says what the hoodie costs **now**. The customer asked what the order **cost**, and no tool knows that price.
The agent answered a slightly different question, and sounded sure. If prices change, `get_order` must return the price that was paid.

Without a question, `python agent.py` asks: "Is the metal mug available? If not, what other mug do you have?" On one computer, the model searched for
"mug", found both, and answered well. On a GitHub runner, the same model searched for "metal mug", and then wrote this:

```text
  search_products({"text":"metal mug"}) -> [{"code": "MUG-355", "name": "Metal mug", "price": "14.00 EUR", "stock": 0}]
answer: The metal mug (MUG-355) is currently out of stock with 0 items available. I have another option: the MUG-350, which costs 12.00 EUR and has a stock level of 10.
```

The other mug is in no result. The model saw its code in the description of a tool, where it is an example, and **invented** the price and the stock. The
real values are 12.50 EUR and 14. A tool does not force the model to use it, so read the calls together with the answer.

## Common mistakes

- **Forgetting to send the message of the model back.** The results then belong to requests that do not exist, and many servers refuse them.
- **Running only the first request of a message.**
- **Showing only the final answer in the log.** When an answer is wrong, you need the calls to see why.
- **An agent for steps that never change.** You pay for decisions that you could have written.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--the-agent-loop).

## Further reading

- [Anthropic: Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), about workflows and agents
