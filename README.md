# Grounded or not?

A small Python CLI that checks individual claims against a support policy. It runs offline using only the standard library (Python 3.10+).

## Run the five examples

```sh
python checker.py
```

## Try your own text

```sh
python checker.py --reference "Shipping is free." --answer "Shipping is free, but delivery takes one day."
```

The first claim is supported by “Shipping is free.” The delivery promise is unsupported because the reference gives no delivery time. The JSON output includes the original evidence for each match. You can also import check(reference, answer) from checker.py.

## How it works

1. Split both texts at sentence boundaries, newlines, semicolons and simple independent clauses joined by “and” or “but”.
2. Index the policy by normalized text. Apply a small list of whole-claim paraphrases and ignore case, extra whitespace and final sentence punctuation. Keep numbers, word order and conditions.
3. Look for a complete match and for a simple opposite such as “Shipping is not free.” If both appear, flag the conflicting reference. If only the opposite appears, mark the claim contradicted.
4. Mark unmatched claims unsupported. This means the rules found no evidence. The claim could still be true.

## Tests

```sh
python -m unittest -v
```

Tests cover the supported, unsupported, mixed, contradictory and unrelated examples, plus altered deadlines, omitted conditions, evidence preservation and inconsistent policies.

## Limits and next step

The rules recognize “Shipping costs nothing” and “You can return items within 14 days.” They can miss other paraphrases. A changed deadline counts as unsupported because interpreting time ranges requires more context. The opposite check only covers simple is/are statements with a single-word predicate. Clause splitting uses a short verb list and skips common conditional sentences to avoid dropping exceptions. It can still misread complex grammar.

Next I would test the rules on real support questions, especially exceptions and different ways to describe deadlines.

## Optional coverage check

Run this example to see a supported claim, an unsupported promise and a missing receipt requirement.

~~~sh
python checker.py --reference "Shipping is free. A receipt is required." --answer "Shipping costs nothing and delivery takes one day." --require "A receipt is required."
~~~

Repeat --require for each fact that must appear. Each must match an unambiguous policy claim. With this option the output contains claims and missing_required. Without it the checker returns just the claim list.
