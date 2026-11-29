import pytest

import app


@pytest.fixture
def client():
    app.app.config.update(TESTING=True)
    app.CURRENT["puzzle"] = None
    app.CURRENT["solution"] = None
    return app.app.test_client()
