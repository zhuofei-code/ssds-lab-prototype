# Decipher Tower, NLP version: floor 1 "Tokens" (design draft, not built)

A second version of Decipher Tower that teaches how computers read text (natural language processing) instead of
Python. This is the plan for its first floor. Nothing here is built yet.

## Decided so far

- **No coding.** Students type ordinary English sentences, watch what the machine does with them, and work out the
  rules themselves.
- **Shared with the Python version:** the 3D scene, the character, the notebook and its check page (match five
  small pictures; all five must be right), and the way the door opens.
- **Optional read-only code:** at the end of each floor a "See the Python behind it" button shows the code. It can
  be read, not edited. Drop it if it does not help.

## What this floor teaches

The first step in reading text by computer: cut a sentence into small pieces (tokens), then replace each piece with
its number in a vocabulary. Every later floor (bag of words, word2vec, attention, ...) starts from here.

## Objects on the floor

**The speaking stone becomes a sentence reader.** A student types an English sentence; the stone shows the pieces
and their numbers. For example:

```
The cat sat.   ->   the | cat | sat | .   ->   [4 6 8 1]
```

**Five tablets on the walls**, each a worked example:

| Tablet | Input | Pieces | Numbers |
|---|---|---|---|
| 1 | `Hello world` | `hello \| world` | `[5 9]` |
| 2 | `Hello, world!` | `hello \| , \| world \| !` | `[5 2 9 3]` |
| 3 | `HELLO World` | `hello \| world` | `[5 9]` |
| 4 | `The cat sat on the mat.` | `the \| cat \| sat \| on \| the \| mat \| .` | `[4 6 8 7 4 10 1]` |
| 5 | `Hello zebra` | `hello \| <unk>` | `[5 0]` |

**Five rules to decode in the notebook:**

1. `|` marks where the sentence is cut: at the spaces.
2. Punctuation is a piece of its own.
3. Upper and lower case don't matter: everything becomes lower case.
4. The numbers in `[ ]` are each piece's place in the vocabulary. The same word always gets the same number
   (both "the"s on tablet 4 are 4).
5. `<unk>` (number 0) means the word is not in the vocabulary.

**The lamp** responds only to number 7. From tablet 4, students can see that 7 is `on`.

| Input | Lamp | What it shows |
|---|---|---|
| `on` | lights | the lamp looks for number 7 |
| `ON!` | lights | the text is lower-cased first, and the punctuation is cut off as its own piece |
| `onn` | stays dark | the word became 0 |

So the machine compares numbers, not letters.

**The door** has the plaque `[5 2 0 3]`. Students must type a sentence that the reader turns into exactly these
numbers. One answer is `Hello, zebra!`; any `Hello, <a word not in the vocabulary>!` works. To open the door you need
both "punctuation is its own piece" and "unknown words are all 0".

**End card** (a sentence or two each):

- This step is called tokenization, and every language model starts with it. Large models cut text more finely,
  into pieces smaller than words.
- A social science example: to count who mentions *immigration* most often in parliamentary debates, the first step
  is tokenization. Handle case and punctuation differently and you get different counts. New slang that is not in
  the vocabulary all becomes `<unk>`, and that information is lost.

**"See the Python behind it"** (read-only, about five lines):

```python
import re
vocab = {"<unk>": 0, ".": 1, ",": 2, "!": 3, "the": 4, "hello": 5, "cat": 6, "on": 7, "sat": 8, "world": 9, "mat": 10, ...}
def read(sentence):
    pieces = re.findall(r"[a-z]+|[^\sa-z]", sentence.lower())
    return [vocab.get(p, 0) for p in pieces]
```

## The planned floors

1. Tokens (this floor)
2. Bag of words
3. How informative a word is (TF-IDF)
4. Sentiment dictionaries
5. Guessing meaning from context (word2vec)
6. Attention
7. Predicting the next word

## Defaults

- **Language:** the examples are in English, because the course is taught in English. Languages written without
  spaces (Chinese, for example) cut text in a different way; that could be a floor of its own later.
- **Vocabulary:** about 200 common English words with fixed numbers, so most sentences students try are recognised.
  Words it does not know show as 0, which is part of the lesson.
- **When to build it:** after the 3D Python floor is settled, using the same engine.
