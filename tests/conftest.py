# see https://docs.pytest.org/en/documentation-restructure/how-to/writing_plugins.html#testing-plugins
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from pytest_httpx._httpx_compat import HTTPXBackend

pytest_plugins = ["pytester"]

# This is to be able to run tests with no backend installed,
# specifically to test this case.
try:
    from pytest_httpx._httpx_compat import get_backends

    available_backends = get_backends()
except RuntimeError:
    available_backends = []


@pytest.fixture(params=available_backends, ids=lambda b: b.name)
def backend(request: pytest.FixtureRequest) -> "HTTPXBackend":
    return request.param


@pytest.fixture
def plugin_tests_conftest(testdir: pytest.Testdir) -> None:
    testdir.makeconftest("""
        import pytest
        from pytest_httpx._httpx_compat import get_backends

        @pytest.fixture(params=get_backends(), ids=lambda b: b.name)
        def backend(request):
            return request.param
        """)
