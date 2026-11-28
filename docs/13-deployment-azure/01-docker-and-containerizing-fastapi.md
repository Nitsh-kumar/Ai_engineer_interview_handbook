---
title: "Docker and containerizing FastAPI"
original_id: "11.1"
part: "13-deployment-azure"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Docker and containerizing FastAPI

## Interview question

“It works locally but the deployed FastAPI container is unreachable. What do you check?”

## Key takeaway

Build reproducible images and keep runtime state external. The server port, identity, configuration and shutdown path are part of deployment correctness.

🧩 Understand it

## Concept

A container packages an application and its runtime dependencies into an image, then starts isolated processes from that image. It is not a full virtual machine. Linux containers normally share the host kernel while namespaces and resource controls isolate process views and resource use.

## How it works

An image contains filesystem layers and configuration. A running container adds writable runtime state. Treat that writable layer as disposable: documents belong in object storage and authoritative job state belongs in a database. Replacing a container should not lose business data. Set memory/CPU limits and verify that the application's concurrency fits those limits.

A FastAPI container starts an ASGI server that imports the app. Bind to the platform's expected interface/port, usually `0.0.0.0` inside the container. `EXPOSE` documents a port; it does not publish it to the network. Use exec-form `CMD` so the server receives termination signals correctly. On shutdown, stop accepting work, finish or cancel bounded requests, close pools and let durable workers recover unfinished jobs according to their acknowledgement policy.

Copy dependency metadata before source code to reuse build layers. Pin dependencies through a reviewed lock process. Pinning an image digest improves reproducibility, but requires a deliberate update process for security fixes. Use `.dockerignore` to exclude credentials, local environments and unnecessary files. Run as a non-root user. Native packages may need a build stage; do not keep compilers in the runtime image without a reason.

## Example

This minimal illustration assumes `requirements.txt` contains the pinned runtime dependencies and `app/main.py` exports `app`. The base tag is an example; select a supported Python version and pin a verified digest in a real reproducible build.

```dockerfile
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --create-home --uid 10001 appuser
COPY --chown=appuser:appuser app ./app
USER appuser
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Run API and Celery workers as separately deployed workloads, even if they use the same image with different commands. Their scaling signals, resource needs and shutdown behavior differ. One ASGI process per container is a simple starting point under a replica orchestrator; multiple processes can be appropriate after measuring memory, CPU and lifecycle behavior. See Part 2 for worker semantics.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would inspect startup logs and confirm the server imported the app, bound to `0.0.0.0`, and used the port configured at ingress. Then I would check readiness, ingress rules and network access. I would also confirm required configuration is present. `EXPOSE` alone does not make the port reachable.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Binding to localhost prevents ingress from reaching the server. A missing native library causes import failure. Unbounded parser memory triggers an out-of-memory kill. A copied `.env` leaks secrets into immutable image layers. Running migrations in every replica can race at startup. A shutdown window shorter than a task can produce redelivery and duplicate effects.

## Trade-offs

Small images start and transfer faster but may complicate native dependency installation. Multiple worker processes improve CPU use but multiply memory and pools. Containers improve repeatability; they do not automatically supply secure networking, backups or autoscaling.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Why avoid root? What survives a restart? Why does copying dependency files first help? How do SIGTERM and the platform grace period interact?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.
