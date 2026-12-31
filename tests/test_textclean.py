import pytest

from textclean.sentences import split_sentences
from textclean.stemmer import measure, stem
from textclean.tokenizer import tokenize


@pytest.mark.parametrize("text, words", [
    ("Don't panic!", ["Do", "n't", "panic", "!"]),
    ("It's Dr. Lee's book.", ["It", "'s", "Dr.", "Lee", "'s", "book", "."]),
    ("Pay $1,250.50 by 5:30", ["Pay", "$", "1,250.50", "by", "5:30"]),
    ("Mail sam@example.com or see https://example.com/a?b=1.", ["Mail", "sam@example.com", "or", "see", "https://example.com/a?b=1", "."]),
    ("The U.S. team won :) wow...", ["The", "U.S.", "team", "won", ":)", "wow", "..."]),
    ("I cannot see abc.com ****", ["I", "can", "not", "see", "abc.com", "****"]),
    ("naïve café 你好", ["naïve", "café", "你好"]), ("", [])])
def test_tokenizer(text, words):
    assert tokenize(text) == words


@pytest.mark.parametrize("text, count", [
    ("Dr. Smith arrived. He sat down.", 2), ("It cost 3.5 dollars. Cheap!", 2), ("J. K. Rowling wrote it.", 1),
    ("We met at 5 p.m. on Monday.", 1), ('"Stop!" she said. He stopped.', 3), ("No ending here", 1), ("i like it. do you?", 2), ("He works at Acme Inc. in Perth.", 1), ("Plan A is best. Go.", 2), ("", 0)])
def test_sentences(text, count):
    assert len(split_sentences(text)) == count


def test_nothing_is_lost_when_splitting():
    text = "One. Two! Three? Dr. Four... five."
    assert " ".join(split_sentences(text)) == text


@pytest.mark.parametrize("word, m", [("tree", 0), ("by", 0), ("trouble", 1), ("oats", 1), ("troubles", 2), ("private", 2)])
def test_measure_from_porters_paper(word, m):
    assert measure(word) == m


@pytest.mark.parametrize("word, expected", [
    ("caresses", "caress"), ("ponies", "poni"), ("cats", "cat"), ("agreed", "agre"), ("plastered", "plaster"), ("motoring", "motor"),
    ("sing", "sing"), ("hopping", "hop"), ("filing", "file"), ("falling", "fall"), ("happy", "happi"), ("sky", "sky"),
    ("relational", "relat"), ("hopefulness", "hope"), ("adjustment", "adjust"), ("adoption", "adopt"), ("probate", "probat"), ("is", "is")])
def test_stems(word, expected):
    assert stem(word) == expected
