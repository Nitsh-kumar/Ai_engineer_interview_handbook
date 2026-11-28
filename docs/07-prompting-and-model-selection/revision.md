## LLM Architecture, Prompt Engineering and Versions — 50 questions

<a id="q-129"></a>16. **How do you design a good prompt?**

→ <a id="ans-q-129"></a>Task/evidence/constraints/output contract; context separation; examples; explicit uncertainty; evaluation and code controls.

<a id="q-130"></a>17. **Why are prompts not security boundaries?**

→ <a id="ans-q-130"></a>Untrusted content can influence generation; authorization and least privilege outside model; validate tools and arguments.

<a id="q-131"></a>18. **How would you evaluate a prompt change?**

→ <a id="ans-q-131"></a>Versioned cases and rubrics; hard checks; human/calibrated grading; cohort failures; quality/cost/latency.

<a id="q-132"></a>19. **How do you optimize a prompt without hurting quality?**

→ <a id="ans-q-132"></a>Measure stage; reduce redundancy/context; better examples/schema; caching where supported; end-to-end trade-offs.

<a id="q-133"></a>20. **When do you choose prompting, RAG or fine-tuning?** 60-MIN CORE

→ <a id="ans-q-133"></a>Instructions/capability; current/private evidence; stable behavior adaptation; combine; neither is a magic knowledge store.

<a id="q-134"></a>21. **When would you use a smaller model?**

→ <a id="ans-q-134"></a>Workload-specific quality threshold; cost/latency; bounded tasks; routing/fallback complexity; evaluate.

<a id="q-163"></a>50. **When should you choose Prompt Caching + RAG over Fine-Tuning?**

→ <a id="ans-q-163"></a>Whenever facts change frequently, strict source citations/ACL trimming are required, or the base model already understands the task format given 3–5 in-context examples.
