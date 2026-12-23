# Reference solution — Order intake

Try the [challenge](../../challenges/order-intake/README.md) first. This is one solution, not the only one.

```bash
cd 01-model-apis/02-intermediate
python solutions/order-intake/intake.py challenges/order-intake/messages.json > /tmp/results.json
python challenges/order-intake/check.py /tmp/results.json
```

```text
message 5: expected {'status': 'accepted', 'total': '63.20'}, got {'id': 5, 'status': 'rejected', 'reason': 'unknown product: LeLe sticker packs'}
11 of 12 correct, 0 wrongly accepted
PASS
```

## Who applies each rule

| Rule | Applied by | Why |
| --- | --- | --- |
| Is it an order? Which products, how many? | Model | It needs to understand language |
| Does the product exist? What does it cost? | Code | The catalog is the truth |
| Is the quantity between 1 and 50? | Code | A rule with one right answer |
| Is one bad line enough to reject? | Code | A business decision |

## The failure that stays

Message 5 was rejected in every run. The model wrote the plural `LeLe sticker packs`, although the schema asks for the singular, and
the catalog has no product with that name. The mistake is **safe**: a person reads the message and corrects it.

Three ways to improve it, each with a price:

- **Compare names more loosely**, for example without a final `s`. It is simple, but a loose rule can also match the wrong product.
- **Send the catalog names as an `enum` in the schema.** The model must then choose one, so it could turn an umbrella into a mug unless
  you also allow "none of these".
- **Use a larger model.** It costs more memory or money.

Before you choose, write more messages: twelve are too few to see whether a change helps. That is the subject of
[`02-evaluation`](../../../../02-evaluation/README.md).

## Interview talking points

- The model extracts and the code decides, so a persuaded model cannot change a price.
- The two kinds of mistake have different costs, so the acceptance rule treats them differently.
- Every failure ends in the same safe place: a rejected message with a reason.
