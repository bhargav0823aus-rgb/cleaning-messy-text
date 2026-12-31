# Code map: Text Preprocessing Using Regex and Stemming

Every file, class, method and function in this project: what it does, and why it is there.

![Code map](code-map.png)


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

All patterns are joined into one long regular expression, `COMBINED`. Each of them gets a short name (`p0`, `p1` and so on), so that afterwards the code can look up which one matched. The order of the list settles every conflict: at each position in the text, the first pattern that fits wins.

To change how something is cut, you add or move one line in `PATTERNS`. Nothing else has to change.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`_which()`](../src/textclean/tokenizer.py#L23) | Finds out which pattern matched a piece of text<br>*Takes* `m` | One pattern has a helper group inside it, which must be ignored | `tokenize_with_types` |
| [`tokenize_with_types()`](../src/textclean/tokenizer.py#L27) | Returns each piece together with the name of the rule that found it<br>*Takes* `text` | Shows why the text was cut where it was | the tests, or you |
| [`tokenize()`](../src/textclean/tokenizer.py#L31) | Splits text and returns only the pieces, as a plain list<br>*Takes* `text` | The simplest way to use the tokeniser | `main` in evaluate.py |

## sentences.py

Decides which full stops really end a sentence.

The text is searched for marks that could end a sentence: `.`, `!` or `?` with a space behind them, or an empty line. For each one, the function looks at the word before it and the letter after it. It cuts there unless it finds a reason not to.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`split_sentences()`](../src/textclean/sentences.py#L10) | Looks at every . ! and ? and skips those after "Dr.", initials and abbreviations<br>*Takes* `text` | A full stop often does not end a sentence | `main` in evaluate.py |

## stemmer.py

The Porter stemmer: cuts word endings in five steps of rules.

The first five functions each answer one small question about a word, such as "does it contain a vowel?". The rules are built from these questions. `stem_steps` then runs the rules in Porter's order and keeps the word after every step, which makes mistakes easy to find.

The lists `STEP2`, `STEP3` and `STEP4` are the rules themselves. They follow the version that Porter published later as code. It differs from his paper in a few small places, such as `bli` in place of `abli`, and an extra rule for `logi`.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`is_consonant()`](../src/textclean/stemmer.py#L8) | Says whether one letter acts as a consonant<br>*Takes* `w`, `i` | The rules depend on it, and y can be either (yes, sky) | `ends_cvc`, `ends_double`, `has_vowel`, `measure` |
| [`measure()`](../src/textclean/stemmer.py#L14) | Counts how often vowels are followed by consonants<br>*Takes* `stem` | Tells the rules whether enough word is left to cut safely | `_replace`, `stem_steps` |
| [`has_vowel()`](../src/textclean/stemmer.py#L19) | Checks that a stem contains a vowel<br>*Takes* `stem` | Stops sing from being cut to s | `stem_steps` |
| [`ends_double()`](../src/textclean/stemmer.py#L23) | Checks for a doubled consonant at the end<br>*Takes* `w` | Turns hopping into hop, not hopp | `stem_steps` |
| [`ends_cvc()`](../src/textclean/stemmer.py#L27) | Checks for consonant, vowel, consonant at the end<br>*Takes* `w` | Decides when to put an e back, as in filing to file | `stem_steps` |
| [`_replace()`](../src/textclean/stemmer.py#L41) | Swaps the longest matching ending for a shorter one<br>*Takes* `w`, `rules` | Steps 2 and 3 are both long lists of such swaps | `stem_steps` |
| [`stem_steps()`](../src/textclean/stemmer.py#L49) | Runs all the steps and keeps the word after each one<br>*Takes* `word` | Lets you watch a word shrink | `stem` |
| [`stem()`](../src/textclean/stemmer.py#L112) | Returns only the final stem<br>*Takes* `word` | The function that everything else calls | `has_vowel`, `main` in evaluate.py, `measure` |

## evaluate.py

Compares all three tools with answers prepared by people.

The test file was made by people who split real text from the web by hand. The code reads their answer, runs each tool on the same text, and compares the two. It compares positions and not only words, because the same word can appear many times.

For sentences, the line breaks in the file would give the answer away. So each paragraph is first joined into one long line, and the tool has to find the endings again.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`read_treebank()`](../src/textclean/evaluate.py#L14) | Reads sentences and words from a file that people split by hand<br>*Takes* `name` | These are the right answers to compare with | `main` |
| [`spans()`](../src/textclean/evaluate.py#L32) | Finds where each word starts and ends in the text<br>*Takes* `text`, `words` | A word only counts if it is cut in exactly the right place | `score_words` |
| [`f1()`](../src/textclean/evaluate.py#L44) | Works out precision, recall and their balance<br>*Takes* `right`, `guessed`, `correct` | The usual way to score how well two sets of cuts agree | `score_sentences`, `score_words` |
| [`score_words()`](../src/textclean/evaluate.py#L49) | Scores a tokeniser and collects its mistakes<br>*Takes* `paragraphs`, `tool` | Used for this tokeniser and for the simple baseline | `main` |
| [`score_sentences()`](../src/textclean/evaluate.py#L60) | Joins each paragraph together, splits it again and compares the endings<br>*Takes* `paragraphs`, `tool` | Used for this splitter and for the simple baseline | `main` |
| [`main()`](../src/textclean/evaluate.py#L76) | Runs every comparison and saves the results | Produces the numbers in the README | you, from the command line |

## plots.py

Draws the results chart.

It only reads `results/metrics.json`, so you can change the look of the chart without running the whole comparison again.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`main()`](../src/textclean/plots.py#L14) | Draws two bar charts comparing each tool with its baseline | Produces the picture in the README | you, from the command line |

## download.py

Fetches the public data this project uses.

Each entry in `FILES` holds an address and a size limit in megabytes. A file that is already there is skipped. If a download turns out larger than its limit, the program stops, because then something other than the expected file is arriving.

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
