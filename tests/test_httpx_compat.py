import pytest

from pytest_httpx._httpx_compat import HTTPXBackend, get_backend


def test_get_backend_finds_matching_backend(backend: HTTPXBackend):
    request = backend.httpx.Request("GET", "https://example.com")

    assert get_backend(request) is backend


def test_get_backend_raises_exc_if_no_matching_backend():
    with pytest.raises(
        RuntimeError,
        match=r"The request object must be of type httpx2?\.Request(?: or httpx.Request)?, "
        "but it is of type int.",
    ):
        # noinspection bad-argument-type
        get_backend(1)
