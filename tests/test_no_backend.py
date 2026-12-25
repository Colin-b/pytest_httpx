import pytest

from tests.conftest import available_backends


@pytest.mark.skipif(
    len(available_backends) > 0,
    reason="This test will fail if any httpx backend is installed.",
)
def test_import_raises_exc() -> None:
    with pytest.raises(RuntimeError) as exception_info:
        import pytest_httpx  # noqa

    assert (
        str(exception_info.value)
        == "pytest-httpx requires at least httpx2 or httpx to be installed. The httpx2 and httpx extras can be used to install them."
    )
