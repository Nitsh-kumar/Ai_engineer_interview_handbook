# Sources and version notes

- [FastAPI async and sync behavior](https://fastapi.tiangolo.com/async/)
- [FastAPI dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/)
- [FastAPI yield dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/)
- [FastAPI lifespan](https://fastapi.tiangolo.com/advanced/events/)
- [FastAPI response models](https://fastapi.tiangolo.com/tutorial/response-model/)
- [FastAPI background tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/)
- [FastAPI uploads](https://fastapi.tiangolo.com/tutorial/request-files/)
- [FastAPI streaming responses](https://fastapi.tiangolo.com/advanced/custom-response/)
- [FastAPI WebSockets](https://fastapi.tiangolo.com/advanced/websockets/)
- [FastAPI security](https://fastapi.tiangolo.com/tutorial/security/)
- [FastAPI deployment concepts](https://fastapi.tiangolo.com/deployment/concepts/)
- [FastAPI containers](https://fastapi.tiangolo.com/deployment/docker/)
- [Starlette thread pool](https://www.starlette.io/threadpool/)
- [Pydantic strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/)
- [ASGI specification](https://asgi.readthedocs.io/en/latest/specs/main.html)
- [WSGI specification, PEP 3333](https://peps.python.org/pep-3333/)
- [HTTP semantics, RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html)
- [JWT best current practices, RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html)
- [Uvicorn deployment and worker deprecation](https://www.uvicorn.org/deployment/)
- [OWASP API Security project](https://owasp.org/www-project-api-security/)

Current checks emphasized async dispatch, finite thread offloading, Pydantic v2 behavior, worker memory and the Uvicorn-worker deprecation. Framework cleanup timing, server worker support, defaults and command-line behavior must be checked against the exact deployed versions. No universal workers-per-core formula is assumed.

Browser-security sources: [FastAPI CORS](https://fastapi.tiangolo.com/tutorial/cors/), [OWASP CSRF prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html), [OWASP XSS prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html).

PAGE 03 · ENGINEERING INTERVIEW PREP
