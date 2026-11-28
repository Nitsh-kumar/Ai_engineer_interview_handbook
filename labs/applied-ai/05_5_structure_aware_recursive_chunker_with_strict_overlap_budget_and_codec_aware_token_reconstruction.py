"""Key Invariants & Boundaries: (1) Retained overlap units count against the next chunk's max_tokens budget (stride = max_tokens - overlap_tokens), so an input like "a b c d\n\ne f g h" with max_tokens=4, overlap_tokens=2 produces ['a b c d', 'c d e f', 'e f g h'] (4, 4, 4 units) rather than overflowing to 6 units; (2) when tokenizer=None (word mode), text is split on whitespace and reconstructed with " ".join(...) (normalizing internal whitespace) with unit_type="words"; (3) when a token codec (such as tiktoken.Encoding exposing .encode() / .decode()) or callable tokenizer (e.g., tokenizer=list) is passed, chunks are reconstructed with the decoder (never by inserting spaces between arbitrary tokens!), multi-byte UTF-8 subword boundaries are backed off cleanly so replacement characters (\ufffd) are never introduced, every emitted chunk's final re-encoded token count is verified against max_tokens, and indivisible units that cannot fit in max_tokens raise an explicit ValueError."""

from typing import Any, Callable, Sequence

def recursive_token_chunker(
    text: str,
    max_tokens: int = 256,
    overlap_tokens: int = 32,
    separators: tuple[str, ...] = ("\n## ", "\n\n", "\n", ". ", " "),
    tokenizer: Any = None,
    detokenizer: Callable[[Sequence[Any]], str] | None = None,
) -> list[dict]:
    '''
    Splits text along structural boundaries first, then packs units into chunks
    that strictly respect max_tokens INCLUDING retained overlap_tokens.
    - Word mode (tokenizer=None): splits on whitespace (s.split()) and joins with " "
      (normalizing consecutive whitespace), reporting unit_type="words".
    - Token mode (tokenizer has .encode/.decode, or callable tokenizer + optional detokenizer):
      reconstructs text via the decoder (never inserting spaces between arbitrary tokens),
      preserves valid UTF-8 across multi-token Unicode characters, and verifies final token count.
    '''
    if max_tokens <= 0:
        raise ValueError("max_tokens must be > 0")
    if overlap_tokens < 0 or overlap_tokens >= max_tokens:
        raise ValueError("overlap_tokens must satisfy 0 <= overlap_tokens < max_tokens")
    if not text or not text.strip():
        return []

    is_word_mode = tokenizer is None
    unit_label = "words" if is_word_mode else "tokens"

    if is_word_mode:
        encode_fn: Callable[[str], list[Any]] = lambda s: s.split()
        decode_fn: Callable[[Sequence[Any]], str] = lambda toks: " ".join(str(t) for t in toks)
    elif hasattr(tokenizer, "encode") and hasattr(tokenizer, "decode"):
        encode_fn = lambda s: list(tokenizer.encode(s))
        decode_fn = lambda toks: tokenizer.decode(list(toks))
    elif callable(tokenizer):
        encode_fn = lambda s: list(tokenizer(s))
        if detokenizer is not None:
            decode_fn = detokenizer
        else:
            def _default_decode(toks: Sequence[Any]) -> str:
                if not toks:
                    return ""
                if all(isinstance(t, str) for t in toks):
                    return "".join(toks)
                if all(isinstance(t, int) for t in toks):
                    return bytes(toks).decode("utf-8", errors="replace")
                raise ValueError("Provide detokenizer or a codec with .encode()/.decode() for non-str tokens")
            decode_fn = _default_decode
    else:
        raise TypeError("tokenizer must be None, a codec with .encode/.decode, or a Callable[[str], Sequence]")

    def _take_safe_prefix(rem_text: str, prefix_context: str) -> tuple[str, str]:
        '''Finds the largest valid UTF-8 prefix of rem_text so (prefix_context + prefix) fits in max_tokens.'''
        rem_toks = encode_fn(rem_text)
        budget = max_tokens - len(encode_fn(prefix_context))
        cut = min(budget, len(rem_toks))
        while cut > 0:
            head_txt = decode_fn(rem_toks[:cut])
            tail_txt = decode_fn(rem_toks[cut:])
            if "\ufffd" not in head_txt and (head_txt + tail_txt == rem_text):
                if len(encode_fn(prefix_context + head_txt)) <= max_tokens:
                    return head_txt, tail_txt
            cut -= 1
        raise ValueError(
            f"max_tokens={max_tokens} (with overlap={overlap_tokens}) is too small to represent "
            f"the next indivisible Unicode unit in {rem_text[:16]!r}"
        )

    def _split_units(segment: str, sep_idx: int = 0) -> list[str]:
        check_seg = segment.strip() if is_word_mode else segment
        if not check_seg:
            return []
        toks = encode_fn(check_seg)
        if not toks:
            return []
        if len(toks) <= max_tokens or sep_idx >= len(separators):
            return [check_seg]
        sep = separators[sep_idx]
        if sep not in check_seg:
            return _split_units(check_seg, sep_idx + 1)
        parts = check_seg.split(sep)
        if is_word_mode:
            rebuilt = [p.strip() for p in parts if p.strip()]
        else:
            rebuilt = [parts[0]] + [sep + p for p in parts[1:]]
        out: list[str] = []
        for part in rebuilt:
            if (part.strip() if is_word_mode else part):
                out.extend(_split_units(part, sep_idx + 1))
        return out

    atomic_units = _split_units(text)
    chunks: list[dict] = []

    if is_word_mode:
        cur_words: list[Any] = []

        def _emit_words(w_list: list[Any]) -> None:
            txt = decode_fn(w_list)
            re_toks = encode_fn(txt)
            if len(re_toks) > max_tokens:
                raise ValueError(f"Emitted chunk exceeded max_tokens ({len(re_toks)} > {max_tokens})")
            chunks.append({
                "chunk_index": len(chunks),
                "text": txt,
                "token_count": len(re_toks),
                "unit_type": unit_label,
            })

        for unit in atomic_units:
            u_words = encode_fn(unit)
            if not u_words:
                continue
            if len(cur_words) + len(u_words) <= max_tokens:
                cur_words.extend(u_words)
                continue
            if cur_words:
                _emit_words(cur_words)
                cur_words = cur_words[-overlap_tokens:] if overlap_tokens > 0 else []
            while len(cur_words) + len(u_words) > max_tokens:
                avail = max_tokens - len(cur_words)
                win = cur_words + u_words[:avail]
                _emit_words(win)
                cur_words = win[-overlap_tokens:] if overlap_tokens > 0 else []
                u_words = u_words[avail:]
            cur_words.extend(u_words)
        if cur_words:
            _emit_words(cur_words)
        return chunks

    # Token mode: pack structural units while verifying exact decoded/re-encoded token budgets
    cur_text = ""

    def _emit_text(txt: str) -> None:
        if not txt:
            return
        tok_cnt = len(encode_fn(txt))
        if tok_cnt > max_tokens:
            raise ValueError(f"Emitted token chunk exceeded max_tokens ({tok_cnt} > {max_tokens})")
        chunks.append({
            "chunk_index": len(chunks),
            "text": txt,
            "token_count": tok_cnt,
            "unit_type": unit_label,
        })

    def _tail_overlap_text(txt: str) -> str:
        if overlap_tokens <= 0 or not txt:
            return ""
        toks = encode_fn(txt)
        ov = min(overlap_tokens, len(toks) - 1) if len(toks) > 1 else 0
        while ov > 0:
            cand = decode_fn(toks[-ov:])
            if "\ufffd" not in cand and txt.endswith(cand) and len(encode_fn(cand)) <= overlap_tokens:
                return cand
            ov -= 1
        return ""

    for unit in atomic_units:
        if not unit:
            continue
        if len(encode_fn(cur_text + unit)) <= max_tokens:
            cur_text = cur_text + unit
            continue
        if cur_text:
            _emit_text(cur_text)
            cur_text = _tail_overlap_text(cur_text)
        rem = unit
        while rem:
            if len(encode_fn(cur_text + rem)) <= max_tokens:
                cur_text = cur_text + rem
                rem = ""
                break
            head_txt, tail_txt = _take_safe_prefix(rem, cur_text)
            emitted = cur_text + head_txt
            _emit_text(emitted)
            cur_text = _tail_overlap_text(emitted)
            rem = tail_txt

    if cur_text:
        _emit_text(cur_text)
    return chunks
