---
title: "Tokens and Tokenization"
original_id: "6.1"
part: "06-llm-internals-inference"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Tokens and Tokenization

## Interview question

“Why did a 500-word chunk work for one model but overflow another?”

## Key takeaway

Count the actual request in the target model's units. Tokenization affects cost, capacity, retrieval chunks, and exact handling of code and identifiers.

🧩 Understand it

## Concept

A token is one item from the model's vocabulary. A tokenizer converts input text into token IDs; the model processes those IDs, not Python strings or human words. A token can represent a word, a word fragment, punctuation, whitespace, or a byte-related fragment. Therefore, “1,000 words” does not define a reliable model input size.

Subword tokenization balances a vocabulary of whole words, which struggles with unfamiliar terms, against character-level input, which makes sequences long. BPE-style training starts with small units and repeatedly merges frequent adjacent pairs. At inference, the saved vocabulary and merge rules determine the segmentation. Other algorithms, including Unigram, use different procedures. Do not describe every tokenizer as BPE. [Tokenizer algorithms](https://huggingface.co/docs/transformers/en/tokenizer_summary).

## How it works

The tokenizer may normalize text, split it into candidate pieces, apply its segmentation algorithm, and map pieces to vocabulary IDs. The precise pipeline belongs to the model artifact. An illustrative vocabulary could contain `"invoice" → 412`, `"_" → 83`, and `"2026" → 905`; these IDs are invented for explanation. IDs have no universal meaning across models. Their numerical distance does not express semantic distance.

Special tokens can mark sequence boundaries, padding, chat roles, or end-of-turn boundaries. A chat template serializes messages into the format expected during training. Thus, counting just the visible user message can miss instructions, role markers, tool schemas, and other input overhead. A model-specific tokenizer and matching chat template are part of the serving contract. [Tokenizer API](https://huggingface.co/docs/transformers/en/main_classes/tokenizer).

Two models can split identical input differently because their vocabularies, training text, algorithms, normalization rules, and templates differ. Code identifiers, UUIDs, decimal numbers, uncommon names, and multilingual text can consume many pieces. Token boundaries do not guarantee semantic or syntactic boundaries.

## Example

Consider an invoice assistant that receives English text, Hindi customer notes, and identifiers such as `INV_2026_00019834`. A character-budget rule tested only on English prose may admit requests that exceed the actual token budget. Measure representative production inputs with the target tokenizer. Record input-token percentiles by document type and language before choosing chunk sizes.

An illustrative local inspection, for a publicly available tokenizer compatible with your installed Transformers version:

```python
from transformers import AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct")
texts = ["invoice approved", "INV_2026_00019834", "चालान स्वीकृत है"]
for text in texts:
    ids = tokenizer.encode(text, add_special_tokens=False)
    print(text, len(ids), tokenizer.convert_ids_to_tokens(ids))
```

This requires downloading tokenizer files; it does not require loading model weights. Treat the printed counts as results for that tokenizer revision, not universal constants. For hosted models without a public tokenizer, use the provider's token-counting facility if available, leave headroom, and compare estimates with reported usage. A provider's final request accounting remains authoritative for billing.

🗣️ Say it: your ~60-second answer

## Strong answer

“Words and tokens are different units. Tokenizers and message templates differ across models, and code or multilingual text can have a different token-to-word ratio. I would count the full serialized request with the target tokenizer or provider counter, reserve output space, and make chunking token-aware. I would also keep paragraph and code boundaries where possible rather than splitting solely on a fixed word count.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Counting characters as tokens creates unpredictable overflow. Stripping whitespace to save tokens can corrupt Python indentation, tables, or identifiers. Replacing the tokenizer independently of model weights can assign IDs to the wrong learned representations. Hard-cutting chunks can remove the unit next to a measurement or split a function from its exception handling.

For [RAG](../09-rag/README.md), also remember that the embedding model's limit and the generation model's limit may differ. A chunk accepted by the generator can already have been truncated during embedding. Validate both stages independently.

## Trade-offs

Smaller chunks reduce per-chunk input but can remove necessary context and increase retrieval overhead. Larger chunks preserve continuity but can dilute relevance and exhaust prompt budgets. A larger tokenizer vocabulary can shorten some sequences but also changes embedding/output-layer size. Application engineers normally choose a supported model-tokenizer pair rather than optimizing this architecture themselves.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Can you compare token IDs across two models? No; IDs are vocabulary-specific.
- Is tokenization a semantic understanding step? No; it is an encoding step that precedes contextual processing.
- Is every unfamiliar word an unknown token? Not necessarily; byte or subword mechanisms can represent unfamiliar text as multiple units.
- Can you truncate arbitrary token bytes and decode safely? Use tokenizer-aware decoding and preserve valid source boundaries; a token can represent only part of a UTF-8 character in some schemes.

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **BPE Subword Tokenization — The LEGO Brick Vocabulary Compressor**

**💡 Mental Model:** Think of a tokenizer as a **LEGO brick factory**. Whole-word vocabularies require millions of custom single-piece molds (failing on every new typo or ID), while character-level bricks (`a`, `b`, `c`) require thousands of tiny pieces to build a single sentence. **Byte-Pair Encoding (BPE)** starts with raw UTF-8 bytes and iteratively fuses the most frequent adjacent pairs into reusable subword bricks (`"in"`, `"voice"`, `"_2026"`). Common English prose snaps together in 1 brick per word (~0.75 words/token), whereas UUIDs, base64 strings, and non-Latin scripts shatter into dozens of tiny byte bricks—quietly multiplying your prefill latency, KV-cache footprint, and API bill.

![BPE Subword Tokenization Pipeline and Token Multiplier Impact](../../assets/diagrams/06-llm-internals-inference-tokens-and-tokenization-1.svg)

Figure 6.1: BPE merges frequent byte pairs into vocabulary IDs, while special chat tokens and non-prose inputs (UUIDs, code, non-Latin scripts) inflate sequence length.

### ✅ When It Shines

- **Zero Out-of-Vocabulary (OOV) crashes:** Byte-level BPE (`tiktoken`, Llama-3, Qwen) falls back to raw UTF-8 bytes so any string encodes losslessly.
- **High compression on common domains:** Large vocabularies (100k–152k tokens) compress common English words and 3-digit numbers into single tokens.

### ⚠️ When It Struggles / Traps

- **Character-manipulation blindness:** Models see atomic integer IDs (`38119`), which is why naive prompts struggle with character reversal, exact letter counting, or mid-token regex splits.
- **Hidden chat/tool overhead:** Role delimiters (`<|im_start|>`) and JSON tool schemas often consume 400–1,500 tokens before the user types a single word.

### 🎯 ~4-YoE Production Rule

- **Never budget by word or character count:** Run exact pre-flight token counting (`tiktoken` or model `apply_chat_template(tokenize=True)`) on the *entire serialized payload*.
- **Replace UUIDs in prompts:** Map 36-char UUIDs (`a8f9-...`) to short integer aliases (`DOC_1`, `DOC_2`) before prompting and translate back post-decode to save 80% token overhead.

<a id="llm-embeddings"></a>
