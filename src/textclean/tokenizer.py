"""Split text into words with one ordered list of patterns. The first pattern that fits wins."""
import re

PATTERNS = [
    ("link", r"(?:https?://|www\.)\S+[\w/]"),
    ("email", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    ("web address", r"[\w-]+(?:\.[\w-]+)*\.(?:com|org|net|edu|gov|info|uk|au|doc|pdf|html?)\b"),
    ("smiley", r"[:;=8]-?[()DPp/\\|]+(?!\w)"),
    ("short form", r"(?:[A-Za-z]\.){2,}"),                          # U.S.  e.g.
    ("title", r"(?:Mr|Mrs|Ms|Dr|Prof|St|Jr|Sr|Inc|Co|Corp|Ltd|vs|etc)\."),
    ("time or date", r"\d+(?:[:/]\d+)+"),
    ("number", r"\d+(?:,\d{3})*(?:\.\d+)?(?:st|nd|rd|th)?"),
    ("not", r"n['’]t\b"),                                            # do + n't
    ("ending", r"['’](?:s|re|ve|ll|d|m)\b"),                         # it + 's
    ("cannot", r"can(?=not\b)"),                                      # can + not
    ("word", r"[^\W\d_]+?(?=n['’]t\b)|[^\W\d_]+"),
    ("repeats", r"\.{2,}|[!?]{2,}|(?P<same>[^\w\s])(?P=same)+"),   # ... !!! ---- *****
    ("symbol", r"[^\w\s]|_"),
]
COMBINED = re.compile("|".join(f"(?P<p{i}>{p})" for i, (_, p) in enumerate(PATTERNS)), re.I)


def _which(m):
    return next(k for k, v in m.groupdict().items() if v is not None and k != "same")


def tokenize_with_types(text):
    return [(m[0], PATTERNS[int(_which(m)[1:])][0]) for m in COMBINED.finditer(text)]


def tokenize(text):
    return [m[0] for m in COMBINED.finditer(text)]
