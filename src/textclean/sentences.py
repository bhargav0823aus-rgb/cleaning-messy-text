"""Decide which full stops end a sentence and which belong to things like "Dr." and "3.5"."""
import re

NEVER_ENDS = {"mr", "mrs", "ms", "dr", "prof", "st", "vs", "e.g", "i.e", "gen", "sen", "rep", "gov", "no", "fig", "jan", "feb",
              "mar", "apr", "aug", "sept", "oct", "nov", "dec"}
SOMETIMES_ENDS = {"inc", "co", "corp", "ltd", "etc", "jr", "sr", "approx", "dept", "ext"}
END = re.compile(r"[.!?]+[\"'”’)\]]*(?=\s|$)|\n\s*\n")


def split_sentences(text):
    out, start = [], 0
    for m in END.finditer(text):
        before, after = text[start:m.start()], text[m.end():].lstrip()
        if m[0].startswith(".") and m[0][:2] != "..":
            last = re.split(r"[\s(\"“]", before)[-1].lower()
            initial = re.search(r"(?:^|\s)[A-Z]$", before)              # the J in "J. Smith"
            if last in NEVER_ENDS or initial:
                continue
            if after[:1].islower() and ("." in last or last in SOMETIMES_ENDS):  # "at 5 p.m. on Monday"
                continue
        if before.strip():
            out.append(text[start:m.end()].strip())
        start = m.end()
    return out + ([text[start:].strip()] if text[start:].strip() else [])
