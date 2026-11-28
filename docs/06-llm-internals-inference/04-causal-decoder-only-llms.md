---
title: "Causal / Decoder-Only LLMs"
original_id: "6.4"
part: "06-llm-internals-inference"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Causal / Decoder-Only LLMs

## Interview question

“What happens after I send a prompt to an LLM?”

## Key takeaway

The core generation cycle is prefix → logits → token choice → append → repeat. Tools, memory persistence, and external actions belong to the system around that cycle.

🧩 Understand it

## Concept

An encoder builds contextual representations of an input, often with access to both left and right context. An encoder-decoder model separately represents the input and generates output while attending to those representations. A decoder-only causal model treats the supplied prompt and generated continuation as one sequence, predicting the next token from the available prefix.

Many widely used generative LLMs follow the decoder-only pattern because a single continuation interface supports many tasks through instructions and examples. This is a common architecture, not a rule that all text-generation models must follow it. Encoder-decoder models remain valid for generation tasks. [Generation guide](https://huggingface.co/docs/transformers/en/llm_tutorial).

## How it works

The prompt is serialized and tokenized. The model processes its prefix and produces vocabulary logits at the final relevant position. A decoding policy selects a token, appends it, and repeats until a stopping condition fires. The output tokens become part of the context for subsequent steps. Detokenization converts token IDs back into text, sometimes incrementally for streaming.

A causal mask prevents a position from attending to later sequence positions. During generation, the future output tokens do not exist yet. During next-token training, the full example may be stored in one tensor, but masking prevents each position from reading its target answer. Teacher forcing lets many next-token training predictions be computed in parallel from known prefixes; it does not imply that inference generates an entire unknown response in one ordinary autoregressive step.

## Example

For the prefix `"Status: invoice"`, suppose the model selects `" approved"`. The next iteration conditions on `"Status: invoice approved"`. A premature incorrect identifier can influence everything after it because the model now sees its own generated token as part of the prefix. This is one reason exact extraction should validate against the source rather than trust fluent continuation.

A conceptual loop, not a provider SDK implementation:

```python
def generate_stream(serialized_messages, output_limit, decoding_config):
    ids = tokenize(serialized_messages)
    state, logits = prefill(ids)
    for _ in range(output_limit):
        token = select_next_token(logits, decoding_config)
        if token == end_token:
            break
        ids.append(token)
        yield decode_incrementally(token)
        state, logits = decode_one(token, state)
```

The state can include the KV cache discussed next. Real serving also handles cancellation, safety checks, constrained output, usage accounting, and transport errors. Speculative decoding and other optimizations can change execution while preserving an autoregressive target distribution under their stated assumptions.

🗣️ Say it: your ~60-second answer

## Strong answer

“The service serializes messages and tools, tokenizes them, and runs the prompt through the model in a prefill phase. The final hidden state produces next-token logits. A decoding policy chooses a token, then the model continues autoregressively, usually reusing cached attention keys and values. It stops at an end marker, configured limit, cancellation, or another stop condition. The service decodes tokens into text and may stream them. Retrieval and tool execution happen only if the surrounding application or service performs them.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A common mistake is assuming an LLM directly executes generated Python or tool calls. It emits tokens or a structured call representation; an execution layer decides whether and how to run it. Another is assuming ordinary conversation automatically updates weights. The conversation usually changes context, not model parameters. See [Agents](../10-agents/README.md) for execution loops and tool boundaries.

## Trade-offs

Autoregressive output is flexible and supports streaming, but long answers require sequential decoding work. More output tokens can increase latency and cost. A concise schema can therefore improve system performance as well as parsing reliability, provided it retains the information the task needs.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Can it revise a token already streamed? Not in the ordinary append-only generation stream; the application needs an explicit correction protocol.
- Does every token require another HTTP call? No; the provider normally runs the generation loop inside one request.
- Why can training be parallel while generation is sequential? Training knows the target sequence; generation must select unknown future tokens.

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

<a id="llm-sampling"></a>
