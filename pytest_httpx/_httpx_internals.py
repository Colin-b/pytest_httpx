import base64
from collections.abc import AsyncIterator, Iterable, Iterator, Sequence
from typing import TYPE_CHECKING, TypeAlias, Union

from pytest_httpx._httpx_compat import HTTPXBackend, get_backends

if TYPE_CHECKING:
    import httpcore
    import httpcore2
    import httpx
    import httpx2

# Those types are internally defined within httpx._types
HeaderTypes: TypeAlias = Union[
    "httpx.Headers",
    "httpx2.Headers",
    dict[str, str],
    dict[bytes, bytes],
    Sequence[tuple[str, str]],
    Sequence[tuple[bytes, bytes]],
]
PrimitiveData: TypeAlias = str | int | float | bool | None
Transport: TypeAlias = Union[
    "httpx.HTTPTransport",
    "httpx.AsyncHTTPTransport",
    "httpx2.HTTPTransport",
    "httpx2.AsyncHTTPTransport",
]


def _iterator_stream_bases() -> list[type]:
    bases: list[type] = []

    for backend in get_backends():
        bases.append(backend.httpx.SyncByteStream)
        bases.append(backend.httpx.AsyncByteStream)

    return bases


class IteratorStream(*_iterator_stream_bases()):  # type: ignore[misc]
    def __init__(self, stream: Iterable[bytes]):
        self._stream = stream

    def __iter__(self) -> Iterator[bytes]:
        yield from self._stream

    async def __aiter__(self) -> AsyncIterator[bytes]:
        for chunk in self._stream:
            yield chunk


def _to_httpx_url(
    backend: HTTPXBackend,
    url: "httpcore.URL | httpcore2.URL",
    headers: list[tuple[bytes, bytes]],
) -> "httpx.URL | httpx2.URL":
    for name, value in headers:
        if b"Proxy-Authorization" == name:
            url_with_credentials: httpx.URL | httpx2.URL = backend.httpx.URL(
                scheme=url.scheme.decode(),
                host=url.host.decode(),
                port=url.port,
                raw_path=url.target,
                userinfo=base64.b64decode(value[6:]),
            )
            return url_with_credentials

    httpx_url: httpx.URL | httpx2.URL = backend.httpx.URL(
        scheme=url.scheme.decode(),
        host=url.host.decode(),
        port=url.port,
        raw_path=url.target,
    )
    return httpx_url


def _proxy_url(
    backend: HTTPXBackend,
    real_transport: Transport,
) -> "httpx.URL | httpx2.URL | None":
    if isinstance(
        real_pool := real_transport._pool,
        (backend.httpcore.HTTPProxy, backend.httpcore.AsyncHTTPProxy),
    ):
        return _to_httpx_url(backend, real_pool._proxy_url, real_pool._proxy_headers)
    return None
