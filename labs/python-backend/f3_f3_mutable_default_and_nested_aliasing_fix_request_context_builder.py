import copy
from typing import Any

# ❌ BUGGY: `tags=[]` is allocated once at def time, and `dict( template )` is a shallow copy
# that shares `template["messages"]` across every request!
def build_request_context_safe(
    user_id: str,
    template: dict[str, Any],
    tags: list[str] | None = None,
) -> dict[str, Any]:
    '''Allocates a fresh list when tags is None and deep-copies nested mutable containers.'''
    safe_tags = list(tags) if tags is not None else []
    ctx = copy.deepcopy(template)
    ctx["user_id"] = user_id
    ctx["tags"] = safe_tags
    ctx.setdefault("messages", [])
    return ctx
