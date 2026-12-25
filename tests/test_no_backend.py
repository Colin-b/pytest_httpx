import pytest

from tests.conftest import available_backends


@pytest.mark.skipif(
    len(available_backends) > 0,
    reason="This test will fail if any httpx backend is installed.",
)
def test_import_raises_exc() -> None:
    with pytest.raises(
        RuntimeError,
        match="pytest-httpx requires either httpx or httpx2 to be installed",
    ):
        import pytest_httpx  # noqa
