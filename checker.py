"""Conservative, sentence-level grounding checks for short policies."""
import argparse
import json
import re

POLICY = "Returns are allowed within 14 days. A receipt is required. Shipping is free."
EXAMPLES = {
    "supported": "Returns are allowed within 14 days. Shipping is free.",
    "unsupported": "Customers receive a prepaid label.",
    "mixed": "A receipt is required, but refunds arrive immediately.",
    "contradiction": "Shipping is not free.",
    "unrelated": "The museum opens at noon.",
}


# Only split when both sides look like independent statements.
VERB = re.compile(r"\b(is|are|takes?|arrives?|costs?|can|must|requires?|includes?)\b", re.I)
CONDITION = re.compile(r"\b(if|unless|except|only|when|provided|however|for|otherwise)\b", re.I)


def claims(text):
    result = []
    for sentence in re.split(r"(?<=[.!?])\s+|[\n;]+", text):
        sentence = sentence.strip()
        if not sentence:
            continue
        parts = re.split(r",?\s+(?:and|but)\s+", sentence, flags=re.I)
        if not CONDITION.search(sentence) and all(VERB.search(p) for p in parts):
            result.extend(parts)
        else:
            result.append(sentence)
    return result


# Whole-claim aliases keep qualifiers and amounts from disappearing.
ALIASES = {
    "shipping costs nothing": "shipping is free",
    "there is no shipping fee": "shipping is free",
    "you must provide a receipt": "a receipt is required",
    "a receipt is mandatory": "a receipt is required",
}


def normalize(text):
    key = " ".join(text.casefold().rstrip(".!").split())
    key = key.replace("’", "'").replace("isn't", "is not").replace("aren't", "are not")
    key = re.sub(r"^you can return items within ([0-9]+) days$",
                 r"returns are allowed within \1 days", key)
    return ALIASES.get(key, key)


def opposite(text):
    # Limit polarity checks to a single simple verb and predicate.
    match = re.fullmatch(r"([\w -]+) (is|are) (not )?([\w-]+)", text)
    if not match:
        return None
    subject, verb, negative, predicate = match.groups()
    return f"{subject} {verb} {'' if negative else 'not '}{predicate}"


def check(reference, answer, required=()):
    """Pass required policy sentences to also report omitted facts."""
    facts = {normalize(line): line for line in claims(reference)}
    results = []
    for claim in claims(answer):
        key = normalize(claim)
        direct = facts.get(key)
        reverse = facts.get(opposite(key))
        if direct and reverse:
            verdict = "conflicting reference"
        elif direct:
            verdict = "supported"
        elif reverse:
            verdict = "contradicted"
        else:
            verdict = "unsupported"
        results.append({"claim": claim, "verdict": verdict,
                        "evidence": [x for x in (direct, reverse) if x]})
    if required:
        covered = {normalize(row["claim"]) for row in results
                   if row["verdict"] == "supported"}
        missing = []
        for fact in required:
            key = normalize(fact)
            if key not in facts or opposite(key) in facts:
                raise ValueError(f"Required fact must be unambiguous in policy: {fact}")
            if key not in covered:
                missing.append(facts[key])
        return {"claims": results, "missing_required": missing}
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference")
    parser.add_argument("--answer")
    parser.add_argument("--require", action="append", default=[],
                        help="Required policy sentence (repeatable)")
    args = parser.parse_args()
    if args.reference is None and args.answer is None and not args.require:
        output = {name: check(POLICY, answer) for name, answer in EXAMPLES.items()}
    elif not (args.reference or "").strip() or not (args.answer or "").strip():
        parser.error("Provide both --reference and --answer with nonempty text.")
    else:
        try:
            output = check(args.reference, args.answer, args.require)
        except ValueError as error:
            parser.error(str(error))
    print(json.dumps(output, indent=2, ensure_ascii=False))
