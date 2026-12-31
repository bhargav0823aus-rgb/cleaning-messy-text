# Cleaning Messy Text

<!-- series -->
*Project 1 of 20 in my NLP from scratch series. Next: [Three Ways to Split Words](https://github.com/bhargav0823aus-rgb/three-ways-to-split-words)*
<!-- /series -->

Before a computer can do anything clever with text, someone has to answer some dull questions. Where does a sentence end? Is *can't* one word or two? Are *connect* and *connections* the same word?

This project answers them with three small tools written from scratch in plain Python: a sentence splitter, a tokeniser (a word splitter) and a Porter stemmer.

![From raw text to stems](images/pipeline.png)

## A worked example

Take this line: `Dr. Lee can't pay $1,250.50 :(`

If you only split at spaces you get `Dr.`, `Lee`, `can't`, `pay`, `$1,250.50` and `:(`. The tokeniser goes further and can tell you why it made each cut:

| Piece | Rule that matched | Why it matters |
|---|---|---|
| `Dr.` | title | this full stop does not end a sentence |
| `Lee` | word | |
| `ca` + `n't` | word, then not | "not" becomes visible, which changes the meaning of what follows |
| `pay` | word | |
| `$` | symbol | |
| `1,250.50` | number | kept whole, not cut at the comma |
| `:(` | smiley | a feeling, not three punctuation marks |

Cutting *can't* into *ca* and *n't* looks odd, but it is a common standard. The ending is always the same token, whichever word it follows.

## How the code works

### 1. The tokeniser is an ordered list of patterns

[tokenizer.py](src/textclean/tokenizer.py) tries each pattern in turn, and the first one that fits wins:

```python
PATTERNS = [
    ("link", r"(?:https?://|www\.)\S+[\w/]"),
    ("email", r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    ...
    ("time or date", r"\d+(?:[:/]\d+)+"),
    ("number", r"\d+(?:,\d{3})*(?:\.\d+)?(?:st|nd|rd|th)?"),
    ("not", r"n['’]t\b"),
```

The order is the whole trick. "Time or date" comes before "number". Otherwise `5:30` would be read as the number `5`, a colon and the number `30`.

### 2. The sentence splitter decides which full stops to ignore

[sentences.py](src/textclean/sentences.py) looks at every `.`, `!` and `?`, then checks for reasons *not* to split:

```python
if last in NEVER_ENDS or initial:            # "Dr." or the J in "J. Smith"
    continue
if after[:1].islower() and ("." in last or last in SOMETIMES_ENDS):  # "at 5 p.m. on Monday"
    continue
```

### 3. The stemmer cuts endings in steps

![Stemming the word generalizations](images/stemming.png)

[stemmer.py](src/textclean/stemmer.py) follows Martin Porter's 1980 rules. The clever part is knowing when to stop. *Hopping* should lose its ending, but *sing* must not become *s*. Porter's answer is a number called the **measure**, which counts how many times a vowel is followed by a consonant:

| Word | Pattern | Measure |
|---|---|---|
| tree | consonants, vowels | 0 |
| trouble | consonants, vowels, consonants, vowel | 1 |
| private | consonants, vowel, consonant, vowel, consonant, vowel | 2 |

A higher measure means there is enough word left to cut safely, so most rules only run when it is high enough.

## Results

**The stemmer gives the official answer for all 23,531 words** on Porter's own test list.

The other two are compared with sentences that people split by hand: 2,077 sentences from emails, reviews, blogs and forums (the test part of UD English EWT).

![Results](results/scores.png)

| | Precision | Recall | F1 |
|---|---|---|---|
| Words: split at spaces | 0.856 | 0.734 | 0.790 |
| **Words: this tokeniser** | 0.966 | 0.985 | **0.976** |
| Sentences: split at every `.` `!` `?` | 0.963 | 0.872 | 0.915 |
| **Sentences: this splitter** | 0.971 | 0.876 | **0.921** |

A word only counts as correct if it starts and ends in exactly the right place.

The sentence splitter is only a little better than the simplest method, and there is a reason. On the development data it missed 221 sentence endings, and **208 of those had no `.`, `!` or `?` at all**. They were headings, signatures and quick messages. No rule about full stops can find those.

## Where it goes wrong

**The stemmer joins words that do not belong together**, and separates some that do. These are what the official algorithm does, not bugs:

| Words | Stems | Problem |
|---|---|---|
| news, new | new, new | different meanings, same stem |
| organization, organ | organ, organ | same |
| university, universe | univers, univers | same |
| relate, relativity | relat, rel | related words, different stems |
| run, ran | run, ran | irregular verbs are not handled |

**The tokeniser needs people to type apostrophes.** *Dont* stays in one piece, and *b/c* is cut into three.

**My first sentence splitter was worse than the simplest method.** It assumed that a lower-case letter after a full stop meant the sentence was still going. That is true in books, but plenty of people online never use capitals. Reading the mistakes one by one made it obvious. The rule now applies only after something that looks like an abbreviation.

## Code map

![Every file and function](docs/code-map.png)

**[Read the full guide](docs/CODE_MAP.md)** to see why each of these 20 functions, classes and methods is there, and what uses it. Every name in the guide links to its code.

## Run it

```bash
pip install -e .[dev]
python -m pytest                  # needs no data
python download.py                # 4 MB of public test data
python -m textclean.evaluate
python -m textclean.plots
```

Or try it yourself:

```python
from textclean.tokenizer import tokenize
from textclean.stemmer import stem

tokenize("I can't wait!")   # ['I', 'ca', "n't", 'wait', '!']
stem("connections")         # 'connect'
```

## Limits

It works for English only. Languages such as Chinese and Japanese do not put spaces between words, so they need a different approach.

## Credits

- M. F. Porter, *An algorithm for suffix stripping* (1980), and the [official word lists](https://tartarus.org/martin/PorterStemmer/)
- [Universal Dependencies English Web Treebank](https://github.com/UniversalDependencies/UD_English-EWT), CC BY-SA 4.0

<!-- series -->
## The whole series

<details>
<summary>All 20 projects</summary>

**Text basics**

1. **Cleaning Messy Text**: tokeniser, sentence splitter, stemmer (you are here)
2. [Three Ways to Split Words](https://github.com/bhargav0823aus-rgb/three-ways-to-split-words): BPE, WordPiece, Unigram
3. [Build a Search Engine](https://github.com/bhargav0823aus-rgb/build-a-search-engine): inverted index, TF-IDF, BM25
4. [Fix My Spelling](https://github.com/bhargav0823aus-rgb/fix-my-spelling): edit distance, noisy channel
5. [Predict the Next Word](https://github.com/bhargav0823aus-rgb/predict-the-next-word): n-grams, Kneser-Ney

**Classic machine learning**

6. [Is This Spam?](https://github.com/bhargav0823aus-rgb/is-this-spam): Naive Bayes
7. [Good Review, Bad Review](https://github.com/bhargav0823aus-rgb/good-review-bad-review): logistic regression
8. [Name That Word Type](https://github.com/bhargav0823aus-rgb/name-that-word-type): hidden Markov model, Viterbi
9. [Find the Names](https://github.com/bhargav0823aus-rgb/find-the-names): conditional random field
10. [How Sentences Fit Together](https://github.com/bhargav0823aus-rgb/how-sentences-fit-together): dependency parser
11. [What Is This About?](https://github.com/bhargav0823aus-rgb/what-is-this-about): LDA topic model
12. [The Short Version](https://github.com/bhargav0823aus-rgb/the-short-version): TextRank, ROUGE

**Neural networks**

13. [Tiny Autograd](https://github.com/bhargav0823aus-rgb/tiny-autograd): automatic differentiation
14. [Networks With Memory](https://github.com/bhargav0823aus-rgb/networks-with-memory): RNN, GRU, LSTM
15. [Reading With Filters](https://github.com/bhargav0823aus-rgb/reading-with-filters): convolutional network
16. [Translate With Attention](https://github.com/bhargav0823aus-rgb/translate-with-attention): seq2seq with attention, BLEU

**Modern language models**

17. [BERT in Miniature](https://github.com/bhargav0823aus-rgb/bert-in-miniature): masked language model
18. [Fine-Tune With Less](https://github.com/bhargav0823aus-rgb/fine-tune-with-less): LoRA
19. [Choosing the Next Word](https://github.com/bhargav0823aus-rgb/choosing-the-next-word): beam search, top-p, speculative decoding
20. [Teach by Preference](https://github.com/bhargav0823aus-rgb/teach-by-preference): DPO

</details>
<!-- /series -->
