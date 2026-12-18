"""A transparent, dependency-free lexical grounding checker."""

import argparse
import json
import re
import sys
from pathlib import Path


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "but",
    "by", "can", "could", "did", "do", "does", "for", "from", "had",
    "has", "have", "he", "her", "hers", "him", "his", "i", "if", "in",
    "into", "is", "it", "its", "may", "might", "must", "my", "of", "on",
    "or", "our", "ours", "she", "should", "that", "the", "their", "theirs",
    "them", "they", "this", "to", "us", "was", "we", "were", "will",
    "with", "would", "you", "your", "yours",
}
WORD_RE = re.compile(r"[a-z0-9]+(?:'[a-z]+)?", re.IGNORECASE)


def claims_from(answer: str) -> list[str]:
    """Split on sentence punctuation and common clause separators."""
    return [part.strip() for part in re.split(r"[.!?;\n]+|\s+\b(?:but|however)\b\s+", answer) if part.strip()]


def content_words(text: str) -> set[str]:
    return {word.lower() for word in WORD_RE.findall(text) if word.lower() not in STOP_WORDS}


def classify_claim(claim: str, reference: str) -> dict:
    """Classify a claim by reference-word coverage and explain the evidence."""
    words = content_words(claim)
    reference_words = content_words(reference)
    matched = sorted(words & reference_words)
    ratio = len(matched) / len(words) if words else 0.0
    if not words:
        verdict = "UNCERTAIN"
    elif ratio >= 0.60:
        verdict = "SUPPORTED"
    elif ratio < 0.30:
        verdict = "NOT SUPPORTED"
    else:
        verdict = "UNCERTAIN"
    return {
        "claim": claim,
        "verdict": verdict,
        "matched_words": matched,
        "unmatched_words": sorted(words - reference_words),
        "coverage": round(ratio, 2),
    }


def check(reference: str, answer: str) -> list[dict]:
    """Return a verdict and word evidence for every claim in the answer."""
    return [classify_claim(claim, reference) for claim in claims_from(answer)]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check answer claims against a reference text.")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--reference", help="Reference policy text")
    source.add_argument("--reference-file", type=Path, help="Path to a UTF-8 reference file")
    answer_source = parser.add_mutually_exclusive_group()
    answer_source.add_argument("--answer", help="Answer text to check")
    answer_source.add_argument("--answer-file", type=Path, help="Path to a UTF-8 answer file")
    parser.add_argument("--examples", action="store_true", help="Print the three built-in examples")
    args = parser.parse_args(argv)

    if args.examples:
        print((Path(__file__).parent / "examples.json").read_text(encoding="utf-8"))
        return 0

    if (args.reference is None) == (args.reference_file is None):
        parser.error("provide exactly one of --reference or --reference-file")
    if (args.answer is None) == (args.answer_file is None):
        parser.error("provide exactly one of --answer or --answer-file")

    try:
        reference = args.reference if args.reference is not None else args.reference_file.read_text(encoding="utf-8")
        answer = args.answer if args.answer is not None else args.answer_file.read_text(encoding="utf-8")
    except OSError as exc:
        parser.error(str(exc))
    print(json.dumps(check(reference, answer), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
