import pytest

import valkey
from tests.conftest import _get_client, skip_if_server_version_lt

pytestmark = [
    pytest.mark.onlynoncluster,
    pytest.mark.standalone_exclusive,
    skip_if_server_version_lt("9.2.0"),
]


@pytest.fixture
def destination(r, request):
    source_db = r.connection_pool.connection_kwargs.get("db", 0)
    if int(r.config_get("databases")["databases"]) < 2:
        pytest.skip("MOVE requires two databases")
    return _get_client(valkey.Valkey, request, db=1 if source_db == 0 else 0)


def test_move_preserves_default_behavior(r, destination):
    db = destination.connection_pool.connection_kwargs["db"]
    r.set("key", "source")
    destination.set("key", "destination")
    assert r.move("key", db) is False
    assert r.move("key", db, replace=False) is False
    assert r.get("key") == b"source"
    assert destination.get("key") == b"destination"
    destination.delete("key")
    assert r.move("key", db) is True
    assert r.get("key") is None
    assert destination.get("key") == b"source"


@pytest.mark.parametrize("expiry", [None, 120000])
def test_move_replace_transfers_value_and_ttl(r, destination, expiry):
    db = destination.connection_pool.connection_kwargs["db"]
    r.set("key", "source", px=expiry)
    destination.set("key", "destination", px=600000)
    assert r.move("key", db, replace=True) is True
    assert r.get("key") is None
    assert destination.get("key") == b"source"
    if expiry is None:
        assert destination.pttl("key") == -1
    else:
        assert 0 < destination.pttl("key") <= expiry


def test_move_replace_missing_source_and_pipeline(r, destination):
    db = destination.connection_pool.connection_kwargs["db"]
    destination.set("key", "destination")
    assert r.move("key", db, replace=True) is False
    assert destination.get("key") == b"destination"
    r.set("key", "source")
    with r.pipeline() as pipe:
        pipe.move("key", db, replace=True)
        assert pipe.execute() == [True]
    assert destination.get("key") == b"source"
