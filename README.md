# Text Preprocessing Using Regex and Stemming

Before a computer can do anything clever with text, someone has to answer some dull questions. Where does a sentence end? Is *can't* one word or two? Are *connect* and *connections* the same word?

This project answers them with three small tools written from scratch in plain Python: a sentence splitter, a tokeniser (a word splitter) and a Porter stemmer.

![From raw text to stems](images/pipeline.png)

## Where this is used

Almost every program that works with text starts with these three steps, even when nobody mentions them:

- A **search engine** stems words, so that a search for *connection* also finds a page about *connecting* things.
- A **chatbot that answers from documents** first cuts them into sentences, because it needs something of the right size to find and quote.
- A **spam filter** counts words, so somebody has to decide what a word is.
- A **program that reads aloud** has to know where a sentence ends, or it will pause after "Dr."

Mistakes made here travel all the way to the end. If "Dr." closes a sentence, the name behind it lands in the next one, and every later step works with the wrong text.

**Is this old-fashioned?** Partly. Large language models do not use stems. They cut text into pieces that they have learned from data. But rules like these are still used around them: to split documents into passages, to clean training text, and to calculate scores for translations and summaries. They also have one advantage that learned tools do not have. For every cut, you can say exactly why it was made.

### The words used on this page

| Term | Meaning |
|---|---|
| Token | one piece of text after cutting: a word, a number or a sign |
| Tokeniser | the tool that does the cutting |
| Stem | what is left of a word without its ending. It does not have to be a real word: *happy* becomes *happi* |
| Regular expression | a pattern that describes text, for example "digits, then a comma, then three more digits" |
| Treebank | a collection of sentences that people have split and labelled by hand |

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

All patterns are joined into one long regular expression. Python walks through the text from left to right. At each position it takes the first pattern in the list that fits, cuts off that piece, and continues behind it:

![Two lines of text, each piece coloured by the rule that cut it](images/rules.png)

These are the patterns that do the difficult work, and what would happen without them:

| Pattern | Catches | Without it |
|---|---|---|
| link | `www.abc.com/x?y=1` | cut at every dot, slash and question mark |
| short form | `U.S.`, `p.m.`, `e.g.` | single letters and dots |
| not | the `n't` in *didn't* | *didn*, an apostrophe and a *t* |
| cannot | the *can* in *cannot* | *cannot* and *can't* would look unrelated |
| repeats | `...`, `!!!`, `-----` | one piece for every dot |

**The word pattern is the clever one.** In *can't*, the word has to stop before the *n*, but in *can* it must not. So the pattern has two halves:

```python
("word", r"[^\W\d_]+?(?=n['’]t\b)|[^\W\d_]+")
```

The first half takes as few letters as possible until *n't* comes next. The part `(?=...)` only looks ahead and takes nothing. If no *n't* follows, the first half fails, and the second half simply takes all the letters.

### 2. The sentence splitter decides which full stops to ignore

[sentences.py](src/textclean/sentences.py) looks at every `.`, `!` and `?`, then checks for reasons *not* to split:

```python
if last in NEVER_ENDS or initial:            # "Dr." or the J in "J. Smith"
    continue
if after[:1].islower() and ("." in last or last in SOMETIMES_ENDS):  # "at 5 p.m. on Monday"
    continue
```

Follow it through `Dr. Smith paid $3.5m at 5 p.m. on Monday. J. Lee didn't! OK?`

| Mark | What the code sees | Decision |
|---|---|---|
| the dot after *Dr* | *dr* is in the list `NEVER_ENDS` | go on |
| the dot in *3.5* | no space behind it | not even looked at |
| the dot after *p.m* | the word contains a dot, and a small letter follows | go on |
| the dot after *Monday* | nothing special | **split** |
| the dot after *J* | one capital letter alone, so it is an initial | go on |
| `!` | always ends a sentence | **split** |
| `?` | always ends a sentence | **split** |

The result is three sentences. There are two lists of abbreviations because they behave differently. *Dr.* and *e.g.* never end a sentence. *Inc.* and *etc.* sometimes do, so there the next letter decides: "Apple Inc. announced" goes on, but "She works for Apple Inc. He does too." is split.

### 3. The stemmer cuts endings in steps

![Stemming the word generalizations](images/stemming.png)

[stemmer.py](src/textclean/stemmer.py) follows Martin Porter's 1980 rules. The clever part is knowing when to stop. *Hopping* should lose its ending, but *sing* must not become *s*. Porter's answer is a number called the **measure**, which counts how many times a vowel is followed by a consonant:

| Word | Pattern | Measure |
|---|---|---|
| tree | consonants, vowels | 0 |
| trouble | consonants, vowels, consonants, vowel | 1 |
| private | consonants, vowel, consonant, vowel, consonant, vowel | 2 |

A higher measure means there is enough word left to cut safely, so most rules only run when it is high enough.

The steps always run in the same order, and each one gets what the last one left over:

| Step | What it does | Examples |
|---|---|---|
| 1a | removes plurals | *caresses* → *caress*, *ponies* → *poni* |
| 1b | removes *-ed* and *-ing*, then repairs the damage | *hopping* → *hop*, *hoping* → *hope* |
| 1c | turns a final *y* into *i* | *happy* → *happi* |
| 2 | shortens long endings | *relational* → *relate* |
| 3 | shortens more of them | *happiness* → *happi* |
| 4 | removes an ending completely | *adjustable* → *adjust* |
| 5 | tidies up a final *e* or double *l* | *relate* → *relat* |

**Why does *happy* become *happi*?** Because *happiness* does too. A stem is a label, not a word. It only has to be the same for words that belong together.

**Step 1b repairs what it breaks.** Without *-ing*, *hopping* leaves *hopp* and *hoping* leaves *hop*. Neither is right. So the code looks at the shape of what is left:

```python
elif ends_double(w) and w[-1] not in "lsz":   # hopp -> hop, but fall, hiss and fizz stay as they are
    w = w[:-1]
elif measure(w) == 1 and ends_cvc(w):         # hop -> hope
    w += "e"
```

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

### How the score works

Take *I can't stop.* The people who made the test data cut it into five pieces: *I*, *ca*, *n't*, *stop* and the full stop. Splitting at spaces gives three: *I*, *can't* and *stop.* Only *I* is in both lists.

- **Precision:** how many of my pieces are right? 1 of 3, which is 0.33.
- **Recall:** how many of the right pieces did I find? 1 of 5, which is 0.20.
- **F1** balances the two: 2 × 0.33 × 0.20 / (0.33 + 0.20) = 0.25.

**Always look at the simplest method first.** An F1 of 0.921 for sentences sounds very good. But splitting at every full stop already gets 0.915, because most full stops really do end a sentence. Without that comparison, the number would promise more than it delivers.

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

## Questions you might ask

**Why not use a library?** spaCy and NLTK do all of this well, and in real work I would use them. I wrote it by hand to find out what they decide for me, and where such decisions go wrong.

**Why not look up the right form in a dictionary?** That is called *lemmatisation*. It turns *ran* into *run*, which a stemmer cannot do, and its results are real words. But it needs a dictionary, and often the type of each word as well. A stemmer needs neither. It is small and fast, and it also works for words that it has never seen.

**Why compare positions and not only words?** The word *the* can appear five times in one text. Comparing positions makes sure that each of them was cut out in the right place.

**What would come next?** Dates such as `01-Feb-02`, phone numbers such as `646-2600`, and rows of underscores. The people behind the test data keep these in one piece, and my tokeniser cuts them up. They are the most common mistakes that are left.

## Limits

It works for English only. Languages such as Chinese and Japanese do not put spaces between words, so they need a different approach.

## Credits

- M. F. Porter, *An algorithm for suffix stripping* (1980), and the [official word lists](https://tartarus.org/martin/PorterStemmer/)
- [Universal Dependencies English Web Treebank](https://github.com/UniversalDependencies/UD_English-EWT), CC BY-SA 4.0
