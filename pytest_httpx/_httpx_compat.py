from dataclasses import dataclass
from functools import cache
from types import ModuleType
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    import httpx
    import httpx2


@dataclass(frozen=True)
class HTTPXBackend:
    name: Literal["httpx", "httpx2"]
    httpx: ModuleType
    httpcore: ModuleType


@cache
def get_backends() -> list[HTTPXBackend]:
    """Return every httpx backend found in the environment."""

    backends = []

    try:
        import httpcore2 as httpcore2_
        import httpx2 as httpx2_
    except ModuleNotFoundError:
        pass
    else:
        backends.append(HTTPXBackend("httpx2", httpx2_, httpcore2_))

    try:
        import httpcore as httpcore_
        import httpx as httpx_
    except ModuleNotFoundError:
        pass
    else:
        # httpx is httpx2 when httpx2.alias_httpx() is called
        if all(backend.httpx is not httpx_ for backend in backends):
            backends.append(HTTPXBackend("httpx", httpx_, httpcore_))

    return backends


def get_backend(request: "httpx.Request | httpx2.Request") -> HTTPXBackend:
    return next(
        backend
        for backend in get_backends()
        if isinstance(request, backend.httpx.Request)
    )
