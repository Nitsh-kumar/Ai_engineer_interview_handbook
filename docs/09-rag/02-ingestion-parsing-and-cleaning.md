---
title: "Ingestion, parsing and cleaning"
original_id: "7.2"
part: "09-rag"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Ingestion, parsing and cleaning

## Interview question

“Users say the correct information exists in the PDF, but retrieval never finds it. What do you check?”

## Key takeaway

Inspect the evidence before tuning retrieval. Keep originals, extraction lineage and resumable processing states.

🧩 Understand it

## Concept

Ingestion is reliable data processing. Parsing extracts content and structure. Cleaning removes noise without destroying meaning. These steps often limit quality more than the choice between two capable embedding models.

## How it works

Validate size, actual file type, encoding and extraction limits before expensive processing. A PDF may contain selectable text, scanned pages, tables or a mixture. OCR is necessary for image-only text, but reading order and table structure still need inspection. Extract headings and coordinates where possible. A two-column page must not become alternating fragments from both columns.

Use content hashes to detect unchanged content. Make ingestion resumable with states such as `received`, `parsing`, `embedding`, `indexing`, `ready`, `failed`. These are application states, not Celery result states. A task can succeed while producing semantically unusable content; quality validation belongs in the pipeline.

Cleaning should remove repeated navigation and extraction artifacts, normalize safe whitespace, and preserve code indentation, units, symbols and negation. Do not collapse `NOT NULL` into `NULL` or remove minus signs from financial tables. Preserve raw originals for reprocessing. An LLM can suggest descriptive tags, but access-control metadata must come from an authoritative policy source.

## Example

A manual contains a table mapping error codes to actions. A parser produces all error codes first, then all actions. Rather than embed this scrambled text, serialize each row with its headers: `Error E104 | Condition: certificate expired | Action: renew certificate`. Attach the table title and page. For a procedure, keep ordered steps and warnings together when feasible.

🗣️ Say it: your ~60-second answer

## Strong answer

“I start with the extracted text rather than the vector database. I check whether the relevant page was parsed, whether OCR was required, whether tables retained their row relationships, and whether the chunk contains the answer. Then I check indexing status, metadata and the embedding version. If the answer is missing before embedding, changing similarity settings cannot fix it.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Empty extraction passes as success. Retries create duplicate records. A malicious archive expands beyond resource limits. URLs lead fetchers to internal endpoints. OCR corrupts identifiers. Deletion removes originals but leaves vectors and saved answers.

## Trade-offs

A richer layout parser can improve tables but costs more and may be slower. OCR every page wastes work on clean digital text. Deduplication should avoid suppressing legitimate versions that share most content.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you detect silent parser failures? How do you process a 2 GB upload? How do you repair only affected documents after a parser bug?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

RAG 101 Cheat Sheet · Module 03 — Document Loaders & Layout Parsing

### 💡 Mental Model: Document Loaders Are the Mouth of Your RAG System

If your document loader chews up a PDF table or reads a two-column page straight across horizontally, every downstream stage—chunking, embeddings, HNSW search, and GPT/Gemini generation—is digesting garbage. **A large share of "my vector database can't find the answer" incidents trace back to silent parsing failures**—where table headers were detached from rows, two-column text was interleaved horizontally, minus signs were stripped, or scanned pages returned empty text. Always measure extraction quality on a stratified sample of your corpus before tuning embeddings or prompts.

![Naive Text Stream vs Layout-Aware Table/Column Serialization & Resumable State Machine SOURCE PDF (2-Col + Table) Col A: Setup 1. Install TLS 2. Verify port Col B: Notes Do NOT disable mTLS in prod. Table 4.2: Error Codes Code | Condition | Action E104 | Cert Expired | Renew TLS E209 | Auth Denied | Check ACL ❌ NAIVE STREAM PARSER (Scrambles Columns & Detaches Table Headers) "Col A: Setup Col B: Notes 1. Install TLS Do NOT disable 2. Verify port mTLS in prod." "Code E104 E209 Condition Cert Expired Auth Denied Action Renew TLS Check ACL" → Result: Vector embeddings lose row association; searching "E104 action" fails completely. ✅ LAYOUT-AWARE PARSER (Bounding-Box Reading Order + Self-Contained Row Serialization) \[Section: Setup | p.14\] "1. Install TLS. 2. Verify port." | \[Warning\] "Do NOT disable mTLS in prod." \[Table 4.2 | p.14\] "Error Code: E104 | Condition: Cert Expired | Action: Renew TLS" → Result: Every row retains its column headers so lexical and semantic queries match row-level facts. IDEMPOTENT & RESUMABLE INGESTION STATE MACHINE (KEYED BY SHA-256 CONTENT_HASH + PARSER_VERSION) 1. RECEIVED 2. PARSING 3. QUALITY_GATE 4. EMBEDDING 5. INDEXING 6. READY](../../assets/diagrams/09-rag-ingestion-parsing-and-cleaning-1.svg)

Figure 7.2A — Layout-aware extraction preserves column reading order and table row headers, backed by a content-hashed state machine.

| ✅ Loader Selection Guide | ⚠️ Silent Ingestion Traps | 🎯 ~4-YoE Production Rule |
| --- | --- | --- |
| **Clean digital text/HTML:** Native DOM/Markdown parser. **Complex PDFs/Tables:** Layout-aware parser (Docling, Unstructured, Azure Document Intelligence). **Charts/Scans:** OCR + Vision LLM page parser. | 0-byte text from scanned PDFs marked `SUCCESS`; regex cleaning stripping `-` or `NOT`; SSRF via user-supplied document URLs; zip bombs exhausting worker RAM. | Add an automated **Quality Gate** between parsing and embedding: reject pages with abnormal character density, broken UTF-8 replacement ratios, or header-less table rows before spending embedding tokens. |
