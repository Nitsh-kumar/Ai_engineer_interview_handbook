---
title: "Multimodal RAG — indexing charts, tables, diagrams & visual documents"
original_id: "7.14"
part: "09-rag"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Multimodal RAG — indexing charts, tables, diagrams & visual documents

**📌 Priority P1 / Optional Specialist Depth:** Master the P0 core foundations first. Study the full internals below when interviewing for roles involving self-hosted GPU serving, fine-tuning, voice/vision pipelines, or advanced multi-hop RAG architectures; otherwise focus on the high-level trade-offs and when-to-use boundaries.

## Interview question

“If you already generate a detailed VLM text summary of a chart at ingestion time, why should you still send the original chart image to the model at query time?”

## Key takeaway

Index rich textual/structural summaries of visual elements for hybrid search, but always expand back to the original image crop for final VLM answer synthesis.

🧩 Understand it

## Concept

**Multimodal RAG** retrieves and reasons over non-textual artifacts—charts, architecture diagrams, scanned schematics, and complex multi-header tables—alongside prose. If a system only embeds extracted text, any insight encoded visually (such as a spike in a latency chart or a firewall arrow in a network diagram) is invisible to retrieval.

## How it works

In **Pattern A (Multi-Vector Summary + Raw Image Parent)**, layout detection crops each figure or complex table into an image asset stored in object storage with a reference ID. During ingestion, a Vision-Language Model (VLM) generates a dense, structured textual transcript (including chart axes, exact data points, markdown table representation, and surrounding figure caption). This text summary is indexed into your standard Hybrid (BM25 + Dense Vector) database as a child record pointing to the raw image URI. At query time, when a figure summary is retrieved, the application fetches the **original image crop** (via short-lived server-authorized bytes, never a public unauthenticated URL) and passes both the image and nearby text to a multimodal generator.

In **Pattern B (Visual Page-Patch Retrieval, e.g., ColPali)**, each document page is rendered as an image and encoded by a vision-language backbone into patch-level multi-vector embeddings scored via ColBERT-style late interaction (`MaxSim`), bypassing brittle PDF text/table extraction altogether.

## Example

```python
# Indexing a chart via Multi-Vector VLM Summary + Parent Image URI
chart_record = {
    "chunk_id": "doc9_p18_fig4",
    "parent_asset_uri": "s3://acme-rag-vault/tenant_42/doc9/p18_fig4.png",
    "modality": "figure_chart",
    "body": (
        "[Manual v9 > §4.3 Performance | Figure 4: p99 Failover Latency by Cluster Size] "
        "Bar chart comparing v8.0 vs v9.0 failover time. At 50 nodes: v8=4.2s, v9=0.8s. "
        "At 200 nodes: v8=18.5s (exceeds 10s SLA threshold line), v9=1.9s."
    ),
}
# At query time: if chunk_id "doc9_p18_fig4" is in Top-5, attach p18_fig4.png bytes to VLM prompt!
```

🗣️ Say it: your ~60-second answer

## Strong answer

“The ingestion-time summary is optimized for *retrieval discovery*, but it is a lossy compression written without knowing the user's future question. A user might ask about a specific visual detail—such as a dashed SLA threshold line, a footnote symbol, or the color-coded legend—that the ingestion summary omitted or misread. Passing the original high-resolution image crop as the parent asset at generation time lets the VLM inspect the primary visual evidence directly for the exact question asked.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

VLM ingestion summary hallucinates numbers on a low-resolution chart thumbnail. Returning long-lived presigned image URLs in citations leaks tenant images when shared. Sending 10 full-page 4K images per query blows up TTFT and token budgets.

## Trade-offs

Pattern A works seamlessly with existing pgvector/BM25 infrastructure but pays VLM cost at ingest. Pattern B eliminates OCR/layout parsing bugs but requires multi-vector storage and higher memory per page.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you secure object-storage URLs for retrieved chart images in a multi-tenant app? How do you control vision token costs when several high-res page images are retrieved?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

RAG 101 Cheat Sheet · Module 12B — Multimodal RAG

### 💡 Mental Model: Don't Blindfold Your Retriever When the Answer Lives in an Architecture Diagram or Financial Chart

Enterprise PDFs, slide decks, and engineering runbooks store critical truth inside **bar charts, network topology diagrams, schematics, and complex visual tables**. Standard text-only RAG drops images completely. Production **Multimodal RAG** uses two primary patterns: **Pattern A (Multi-Vector Vision Summary + Raw Image Parent)** and **Pattern B (Late-Interaction Visual Page Patch Retrieval like ColPali / Multimodal Embeddings)**—and crucially passes the **original high-resolution image crop** to a Vision-Language Model (VLM) at answer time.

![Multimodal RAG: Multi-Vector Vision Summary Indexing vs Native Visual Page Embeddings PATTERN A: MULTI-VECTOR VLM CAPTION/TABLE SUMMARY + RAW IMAGE PARENT (MOST POPULAR IN PROD) 1. Crop Figure/Chart Save PNG to Object Store uri: s3://.../fig4_p18.png 2. VLM Structured Description Extract axes, series values, topology arrows & OCR labels 3. Hybrid Index Summary Works with existing Text Embedding + BM25 Store! 4. VLM Answer Synthesis Pass BOTH text summary AND raw PNG bytes to Gemini/GPT! PATTERN B: NATIVE VISUAL PAGE PATCH RETRIEVAL (ColPali / ColQwen2 — ZERO OCR PIPELINE) 1. Render PDF Page Image No fragile PDF text/table parser or OCR required 2. Vision Patch Embeddings Grid of patch vectors per page (Quantized binary/int8 vectors) 3. Late Interaction MaxSim Query tokens match visual page patches directly 4. Send Top-K Page PNGs VLM reads chart + layout natively with bounding box](../../assets/diagrams/09-rag-multimodal-rag-indexing-charts-tables-diagrams-and-visual-documents-1.svg)

Figure 7.14A — Multimodal RAG comparing VLM Multi-Vector Summary indexing (Pattern A) with Visual Patch Retrieval (Pattern B).
