# Code map: Cleaning Messy Text

Every file, class, method and function in this project: what it does, and why it is there.

![Code map](code-map.png)

Each box is a file. Orange boxes are the ones you run. An arrow from A to B means that A uses something from B.

## Files

| File | What it is for | Uses |
|---|---|---|
| [tokenizer.py](../src/textclean/tokenizer.py) | Splits text into words with one ordered list of patterns. | nothing else here |
| [sentences.py](../src/textclean/sentences.py) | Decides which full stops really end a sentence. | nothing else here |
| [stemmer.py](../src/textclean/stemmer.py) | The Porter stemmer: cuts word endings in five steps of rules. | nothing else here |
| [evaluate.py](../src/textclean/evaluate.py) | Compares all three tools with answers prepared by people. | [sentences.py](#sentencespy), [stemmer.py](#stemmerpy), [tokenizer.py](#tokenizerpy) |
| [plots.py](../src/textclean/plots.py) | Draws the results chart. | nothing else here |
| [download.py](../download.py) | Fetches the public data this project uses. | nothing else here |

## tokenizer.py

Splits text into words with one ordered list of patterns.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`_which()`](../src/textclean/tokenizer.py#L23) | Finds out which pattern matched a piece of text | One pattern has a helper group inside it, which must be ignored | `tokenize_with_types` |
| [`tokenize_with_types()`](../src/textclean/tokenizer.py#L27) | Returns each piece together with the name of the rule that found it | Shows why the text was cut where it was | the tests, or you |
| [`tokenize()`](../src/textclean/tokenizer.py#L31) | Splits text and returns only the pieces, as a plain list | The simplest way to use the tokeniser | `main` in evaluate.py |

## sentences.py

Decides which full stops really end a sentence.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`split_sentences()`](../src/textclean/sentences.py#L10) | Looks at every . ! and ? and skips those after "Dr.", initials and abbreviations | A full stop often does not end a sentence | `main` in evaluate.py |

## stemmer.py

The Porter stemmer: cuts word endings in five steps of rules.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`is_consonant()`](../src/textclean/stemmer.py#L8) | Says whether one letter acts as a consonant | The rules depend on it, and y can be either (yes, sky) | `ends_cvc`, `ends_double`, `has_vowel`, `measure` |
| [`measure()`](../src/textclean/stemmer.py#L14) | Counts how often vowels are followed by consonants | Tells the rules whether enough word is left to cut safely | `_replace`, `stem_steps` |
| [`has_vowel()`](../src/textclean/stemmer.py#L19) | Checks that a stem contains a vowel | Stops sing from being cut to s | `stem_steps` |
| [`ends_double()`](../src/textclean/stemmer.py#L23) | Checks for a doubled consonant at the end | Turns hopping into hop, not hopp | `stem_steps` |
| [`ends_cvc()`](../src/textclean/stemmer.py#L27) | Checks for consonant, vowel, consonant at the end | Decides when to put an e back, as in filing to file | `stem_steps` |
| [`_replace()`](../src/textclean/stemmer.py#L41) | Swaps the longest matching ending for a shorter one | Steps 2 and 3 are both long lists of such swaps | `stem_steps` |
| [`stem_steps()`](../src/textclean/stemmer.py#L49) | Runs all the steps and keeps the word after each one | Lets you watch a word shrink | `stem` |
| [`stem()`](../src/textclean/stemmer.py#L112) | Returns only the final stem | The function that everything else calls | `has_vowel`, `main` in evaluate.py, `measure` |

## evaluate.py

Compares all three tools with answers prepared by people.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`read_treebank()`](../src/textclean/evaluate.py#L14) | Reads sentences and words from a file that people split by hand | These are the right answers to compare with | `main` |
| [`spans()`](../src/textclean/evaluate.py#L32) | Finds where each word starts and ends in the text | A word only counts if it is cut in exactly the right place | `score_words` |
| [`f1()`](../src/textclean/evaluate.py#L44) | Works out precision, recall and their balance | The usual way to score how well two sets of cuts agree | `score_sentences`, `score_words` |
| [`score_words()`](../src/textclean/evaluate.py#L49) | Scores a tokeniser and collects its mistakes | Used for this tokeniser and for the simple baseline | `main` |
| [`score_sentences()`](../src/textclean/evaluate.py#L60) | Joins each paragraph together, splits it again and compares the endings | Used for this splitter and for the simple baseline | `main` |
| [`main()`](../src/textclean/evaluate.py#L76) | Runs every comparison and saves the results | Produces the numbers in the README | you, from the command line |

## plots.py

Draws the results chart.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`main()`](../src/textclean/plots.py#L14) | Draws two bar charts comparing each tool with its baseline | Produces the picture in the README | you, from the command line |

## download.py

Fetches the public data this project uses.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`main()`](../download.py#L15) | Downloads each file once, and stops if a file is larger than expected | The data belongs to others, so it is fetched from them and not stored here | you, from the command line |

## Tests

Each test checks one promise that the code makes.

**[test_textclean.py](../tests/test_textclean.py)**

- Tokenizer
- Sentences
- Nothing is lost when splitting
- Measure from porters paper
- Stems
