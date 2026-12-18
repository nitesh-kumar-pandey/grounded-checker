# Grounded Checker

A small, deterministic checker for comparing an answer with a policy reference. It splits an answer into claims and classifies each claim as **SUPPORTED**, **NOT SUPPORTED**, or **UNCERTAIN** based on matching words in the reference. It does not use an AI model.

## Run it

Python 3.10 or later is required. From this folder, run:

```bash
python checker.py --reference "Customers may return unopened items within 30 days." --answer "Customers can return unopened items within 30 days."
```

Or pass text files:

```bash
python checker.py --reference-file policy.txt --answer-file answer.txt
```

Run the self-authored examples with `python checker.py --examples` and tests with `python -m unittest`.

## How the checker works

The checker normalizes text, splits answers into sentences and clauses, and compares the content words of each claim with the reference. A claim is **SUPPORTED** when at least 60% of its content words occur in the reference. It is **NOT SUPPORTED** when fewer than 30% occur. In between, it returns **UNCERTAIN**. Common function words are ignored. These are transparent lexical heuristics, not semantic understanding: a contradiction can share many words and be marked supported. Review the result, especially for negation, numbers, dates, and paraphrases.

## Examples

The four examples in `examples.json` are authored for this project. They demonstrate a supported answer, an unsupported answer, a partially overlapping claim that receives an uncertain verdict, and a mixed answer containing supported and unsupported claims.

## One improvement I would make

I would improve contradiction and paraphrase detection. This version uses word overlap, so it can miss equivalent wording or mark a claim as supported when it repeats policy words but changes their meaning.
