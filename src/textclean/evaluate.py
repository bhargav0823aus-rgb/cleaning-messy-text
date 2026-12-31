"""Compare all three tools with answers prepared by people."""
import json
import os
import re
from pathlib import Path

from .sentences import split_sentences
from .stemmer import stem
from .tokenizer import tokenize

DATA = Path(os.environ.get("DATA_DIR", "data"))


def read_treebank(name):
    """Returns [(sentence text, [words])], grouped into paragraphs."""
    paragraphs, text, words = [[]], None, []
    for line in (DATA / name).read_text(encoding="utf-8").splitlines():
        if line.startswith(("# newdoc", "# newpar")) and paragraphs[-1]:
            paragraphs.append([])
        elif line.startswith("# text = "):
            text = line[9:]
        elif line and line[0].isdigit():
            cols = line.split("\t")
            if cols[0].isdigit():
                words.append(cols[1])
        elif not line and words:
            paragraphs[-1].append((text, words))
            words = []
    return [p for p in paragraphs if p]


def spans(text, words):
    """Where each word sits in the text, so that a split in the wrong place counts as wrong."""
    out, at = set(), 0
    for w in words:
        found = text.find(w, at)
        if found < 0:
            continue
        out.add((found, found + len(w)))
        at = found + len(w)
    return out


def f1(right, guessed, correct):
    p, r = correct / guessed, correct / right
    return {"precision": round(p, 4), "recall": round(r, 4), "f1": round(2 * p * r / (p + r), 4)}


def score_words(paragraphs, tool):
    right = guessed = correct = 0
    mistakes = []
    for text, words in (s for p in paragraphs for s in p):
        a, b = spans(text, words), spans(text, tool(text))
        right, guessed, correct = right + len(a), guessed + len(b), correct + len(a & b)
        if a != b:
            mistakes.append((text, sorted(text[i:j] for i, j in a - b), sorted(text[i:j] for i, j in b - a)))
    return f1(right, guessed, correct), mistakes


def score_sentences(paragraphs, tool):
    """Join each paragraph back together, split it again, and compare where the sentences end."""
    right = guessed = correct = 0
    for p in paragraphs:
        ends, at = set(), 0
        for text, _ in p:
            at += len(re.sub(r"\s", "", text))
            ends.add(at)
        mine, at = set(), 0
        for s in tool(" ".join(t for t, _ in p)):
            at += len(re.sub(r"\s", "", s))
            mine.add(at)
        right, guessed, correct = right + len(ends), guessed + len(mine), correct + len(ends & mine)
    return f1(right, guessed, correct)


def main():
    words, stems = ((DATA / f).read_text().split() for f in ("porter_words.txt", "porter_stems.txt"))
    test = read_treebank("ewt_test.conllu")
    tokens, mistakes = score_words(test, tokenize)
    report = {
        "stemmer": {"words": len(words), "same_as_official": sum(stem(w) == s for w, s in zip(words, stems)),
                    "different_words": len(set(words)), "different_stems": len(set(stems))},
        "words": {"split at spaces": score_words(test, str.split)[0], "this tokeniser": tokens},
        "sentences": {"split at every . ! ?": score_sentences(test, lambda t: re.split(r"(?<=[.!?])\s+", t)),
                      "this splitter": score_sentences(test, split_sentences)},
        "test_sentences": sum(map(len, test))}
    Path("results").mkdir(exist_ok=True)
    Path("results/metrics.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    import collections
    print(collections.Counter(w for _, a, _ in mistakes for w in a).most_common(15))


if __name__ == "__main__":
    main()
