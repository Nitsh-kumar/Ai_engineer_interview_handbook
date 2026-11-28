# Sources and verification notes

Technical behavior was checked against primary documentation where available. The examples, thresholds, timing budgets and prices are instructional; they are not production benchmarks. Embedding model limits, provider prices and managed-service capabilities must be checked for the deployed version.

- Requested reference: [Anushka Bajpai — RAG 101 CHEAT SHEET](https://medium.com/@anushka.datascoop/rag-101-cheat-sheet-08319806df1b). Accessible text was reviewed; image-only content was not used as implementation evidence. Its broad survey informed coverage, while the treatment above qualifies absolute claims and adds independent examples.
- [Lewis et al. — Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401). Original research framing for combining retrieval with generation; this handbook describes practical application pipelines rather than claiming every pipeline implements the paper's training architecture.
- [pgvector upstream README](https://github.com/pgvector/pgvector). Verified operator/index compatibility, approximate-search behavior and filtering. Iterative scanning requires extension support from version 0.8.0 onward; verify the installed release and settings.
- [PostgreSQL announcement: pgvector 0.8.0](https://www.postgresql.org/about/news/pgvector-080-released-2952/). Confirms the release boundary for iterative index scans.
- [Azure AI Search — hybrid search overview](https://learn.microsoft.com/en-us/azure/search/hybrid-search-overview) and [hybrid ranking with RRF](https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking). Primary service documentation for lexical/vector fusion and ranking stages; service-specific limits are deliberately not generalized here.
- [Anthropic — contextual retrieval](https://www.anthropic.com/engineering/contextual-retrieval). Primary description of adding document-specific context to indexed chunks. Reported vendor benchmark gains should not be assumed for another corpus.
- [Gao et al. — Precise Zero-Shot Dense Retrieval without Relevance Labels (HyDE)](https://arxiv.org/abs/2212.10496). Foundation for hypothetical document embeddings.
- [Rackauckas — RAG-Fusion: a New Take on Retrieval-Augmented Generation](https://github.com/Raudaschl/rag-fusion). Primary methodology for multi-query expansion and reciprocal rank fusion.
- [Asai et al. — Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection (ICLR 2024)](https://arxiv.org/abs/2310.11511). Architecture for reflection tokens and adaptive retrieval control.
- [Yan et al. — Corrective Retrieval Augmented Generation (CRAG)](https://arxiv.org/abs/2401.15884). Standard architecture for post-retrieval confidence evaluation, document refinement, and web search fallback.
- [Edge et al. — From Local to Global: A Graph RAG Approach to Query-Focused Summarization (Microsoft GraphRAG)](https://arxiv.org/abs/2404.16130). Entity-relationship graph hierarchy and Leiden community summarization.
- [Faysse et al. — ColPali: Efficient Document Retrieval with Vision Language Models](https://arxiv.org/abs/2407.01449). Late interaction vision-language multi-vector retrieval directly over document page images.

[Back to Master Index](../../README.md#parts)

PAGE 08 · ENGINEERING INTERVIEW PREP
