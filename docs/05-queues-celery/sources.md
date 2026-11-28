# Sources and version notes

Failure semantics were checked against Celery **5.6.3 stable** documentation on 15 October 2026. Development documentation already shows changes in acknowledgment and connection-loss behavior; do not copy upcoming defaults into an installed 5.x deployment. Pool and transport support must be checked for the actual version.

- [Celery tasks: acknowledgment, retry and rejection](https://docs.celeryq.dev/en/stable/userguide/tasks.html)
- [Configuration: acknowledgment, lost workers and connection loss](https://docs.celeryq.dev/en/stable/userguide/configuration.html)
- [Redis transport: visibility timeout and caveats](https://docs.celeryq.dev/en/stable/getting-started/backends-and-brokers/redis.html)
- [RabbitMQ transport](https://docs.celeryq.dev/en/stable/getting-started/backends-and-brokers/rabbitmq.html)
- [Optimization and prefetch](https://docs.celeryq.dev/en/stable/userguide/optimizing.html)
- [Periodic tasks](https://docs.celeryq.dev/en/stable/userguide/periodic-tasks.html)
- [Concurrency](https://docs.celeryq.dev/en/stable/userguide/concurrency/index.html)
- [Calling tasks and ETA warnings](https://docs.celeryq.dev/en/stable/userguide/calling.html)
- [RabbitMQ consumer acknowledgments and publisher confirms](https://www.rabbitmq.com/docs/confirms)
- [RabbitMQ dead-letter exchanges](https://www.rabbitmq.com/docs/dlx)
- [RabbitMQ consumer acknowledgment timeout](https://www.rabbitmq.com/docs/consumers)

PAGE 06 · ENGINEERING INTERVIEW PREP
