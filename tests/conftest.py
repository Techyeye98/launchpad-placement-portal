import pytest
from django.core.management import call_command

from ai_engine import llm


@pytest.fixture(autouse=True)
def offline_llm():
    """Default: the model 'fails' so every AI feature uses its fallback. Tests that need a reply set their own fake."""
    def boom(prompt, system):
        raise ConnectionError("model offline in tests")
    llm.set_fake(boom)
    yield
    llm.set_fake(None)


@pytest.fixture
def demo(db):
    call_command("seed_demo", verbosity=0)


def login(client, username):
    assert client.login(username=username, password="Demo@1234")
    return client
