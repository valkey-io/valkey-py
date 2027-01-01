import pytest
import pytest_asyncio

from tests.conftest import skip_if_server_version_lt

pytestmark = [
    pytest.mark.onlynoncluster,
    pytest.mark.standalone_exclusive,
    skip_if_server_version_lt("9.2.0"),
]


@pytest_asyncio.fixture
async def destination(r, create_valkey):
    source_db = r.connection_pool.connection_kwargs.get("db", 0)
    if int((await r.config_get("databases"))["databases"]) < 2:
        pytest.skip("MOVE requires two databases")
    return await create_valkey(db=1 if source_db == 0 else 0)


async def test_move_preserves_default_behavior(r, destination):
    db = destination.connection_pool.connection_kwargs["db"]
    await r.set("key", "source")
    await destination.set("key", "destination")
    assert await r.move("key", db) is False
    assert await r.move("key", db, replace=False) is False
    assert await r.get("key") == b"source"
    assert await destination.get("key") == b"destination"
    await destination.delete("key")
    assert await r.move("key", db) is True
    assert await r.get("key") is None
    assert await destination.get("key") == b"source"


@pytest.mark.parametrize("expiry", [None, 120000])
async def test_move_replace_transfers_value_and_ttl(r, destination, expiry):
    db = destination.connection_pool.connection_kwargs["db"]
    await r.set("key", "source", px=expiry)
    await destination.set("key", "destination", px=600000)
    assert await r.move("key", db, replace=True) is True
    assert await r.get("key") is None
    assert await destination.get("key") == b"source"
    if expiry is None:
        assert await destination.pttl("key") == -1
    else:
        assert 0 < await destination.pttl("key") <= expiry


async def test_move_replace_missing_source_and_pipeline(r, destination):
    db = destination.connection_pool.connection_kwargs["db"]
    await destination.set("key", "destination")
    assert await r.move("key", db, replace=True) is False
    assert await destination.get("key") == b"destination"
    await r.set("key", "source")
    async with r.pipeline() as pipe:
        pipe.move("key", db, replace=True)
        assert await pipe.execute() == [True]
    assert await destination.get("key") == b"source"
