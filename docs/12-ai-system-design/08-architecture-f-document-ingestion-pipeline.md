---
title: "Architecture F — Document ingestion pipeline"
original_id: "10.8"
part: "12-ai-system-design"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Architecture F — Document ingestion pipeline

## Interview question

“A document has some vectors indexed, then the worker crashes. How do you recover?”

## Key takeaway

Treat ingestion as a versioned state machine. Safe retries require stable identity, while safe serving requires a clear publication boundary.

🧩 Understand it

## Concept

An ingestion pipeline converts untrusted files into searchable, versioned evidence. It needs reproducibility, bounded resource use and recovery more than a single fast upload response.

## How it works

**Step 1: accept a durable source.** The API authorizes upload, validates size/type expectations and creates a document/job record. Upload directly to object storage through a short-lived, narrowly scoped mechanism where appropriate. A finalization call confirms the expected object exists and binds its checksum/version. Do not put a multi-megabyte PDF inside a broker message; send its reference.

**Step 2: stage work by resource profile.** A durable queue triggers validation and parsing. CPU-bound parsers, memory-heavy OCR and network-bound embedding requests have different scaling behavior. Separate queues/workers when a workload can starve another. Apply file size, page count, decompression and execution limits; file extensions alone are not a safety check. Store extracted text and parsing warnings so failures can be diagnosed without rerunning every stage.

**Step 3: make outputs deterministic enough to reconcile.** Identify a run by tenant, source ID, source version and pipeline version. Give chunks stable identifiers within that run. Embedding writes use upserts or uniqueness constraints. Record stage status, attempts and artifacts. Batch embeddings according to provider limits and retry only failed batches where supported. Avoid embedding unchanged text again using a content hash that includes embedding model/configuration.

**Step 4: publish atomically at the application level.** Write all chunks for a candidate version, validate counts/quality and mark that version active in the authoritative store. Retrieval excludes candidate versions. A separate search service may not share a transaction with PostgreSQL; implement a publication/reconciliation protocol and do not claim distributed atomicity. Old versions can be deleted after cutover and retention checks.

**Step 5: operate the backlog.** Watch oldest-job age, stage throughput, failures by file type, model throttles and cost per document. Scale on backlog age and service time, bounded by downstream capacity. Use retries for transient network issues, quarantine deterministic parser failures, and expose actionable job status. Queue dead letters need an inspection and replay procedure, not indefinite accumulation.

## Example

Assume 10,000 documents arrive in one hour, mean processing time is 12 seconds per document and work can be independently parallelized. Arrival rate is about 2.78 documents/second; approximately 34 continuously occupied worker slots are needed just to match arrivals at that mean service time. This estimate ignores overhead, variance and stage bottlenecks, so provision headroom and measure each stage. If embedding quota is the limiting factor, 100 parser workers only create more waiting artifacts.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would keep that version unpublished. The retry would reuse the run and chunk IDs, so completed writes can be recognized or safely upserted. After the expected chunks are present and validated, I would publish the new version. A reconciliation job would find abandoned partial runs and clean them up. The previously published version stays available during the retry.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A parser can consume excessive memory on a small malicious file. A stale ingestion job can recreate a deleted document; check source status/tombstones before publication. An expired object URL can cause repeated fetch failures. Repeated OCR retries can become expensive. A poison document can occupy every worker if retries are immediate and unlimited. Indexing success does not prove extraction quality; inspect text coverage and representative queries.

## Trade-offs

Fine-grained stages improve retry precision and observability but add coordination and storage. Whole-document retries are simpler for small files. Keeping parsed artifacts speeds reprocessing at a storage/privacy cost. Batch embedding lowers overhead but enlarges the unit of failure and waiting time.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you reprocess after changing the chunker? What if the PDF is encrypted? How do you stop duplicate uploads? How does deletion race with ingestion?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

SYSTEM DESIGN BLUEPRINT F**High-Throughput Document Ingestion — Staged State Machine & Atomic Version Cutover**

**💡 Architecture Walk-Through:** Never parse, chunk, and embed a 200-page PDF inside an HTTP upload request, and never delete old chunks before new chunks finish indexing (which creates a "blind spot" where search returns zero answers). Use a **Staged Ingestion State Machine with Atomic Version Cutover**:

1. **Presigned Blob Upload + Content SHA-256 Dedup:** Client uploads directly to S3/Azure Blob; API records `doc_version = v+1 (STAGING)` and skips unchanged `content_sha256` hashes.
2. **Stage-Isolated Workers:** Separate OCR/Layout CPU workers from high-batch Embedding GPU/API workers so a slow PDF doesn't block embedding throughput.
3. **Blue/Green Version Flip:** Write all new chunks with `doc_version = v+1`; once 100% of chunks succeed, atomically flip `active_version = v+1` in Postgres/index metadata and asynchronously garbage-collect `doc_version = v`.

![Architecture F Document Ingestion Pipeline Blueprint](../../assets/diagrams/12-ai-system-design-architecture-f-document-ingestion-pipeline-1.svg)

Figure 10.7 — Architecture F: Staged document ingestion with chunk-level hash reuse and atomic `active_version` pointer cutover so readers never see half-indexed documents.
