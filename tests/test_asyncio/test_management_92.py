import asyncio
import time

import pytest

from tests.conftest import skip_if_server_version_lt
from valkey.exceptions import DataError

pytestmark = [
    pytest.mark.onlynoncluster,
    pytest.mark.standalone_exclusive,
    skip_if_server_version_lt("9.2.0"),
]


async def test_acl_roles_and_digest(r):
    name = "valkey-py-test-role"
    await r.acl_delrole(name)
    original_digest = await r.acl_digest()
    assert isinstance(original_digest, str)
    assert len(original_digest) == 64
    try:
        assert await r.acl_getrole(name) is None
        assert await r.acl_setrole(name, "+get", "~data:*", "(+set ~other:*)") is True
        assert name in await r.acl_roles()
        role = await r.acl_getrole(name)
        assert role["keys"] == b"~data:*"
        assert b"+get" in role["commands"]
        assert role["selectors"][0]["keys"] == b"~other:*"
        assert role["users"] == []
        assert await r.acl_digest() != original_digest
        assert await r.acl_delrole(name, "valkey-py-missing-role") == 1
        assert await r.acl_getrole(name) is None
        assert await r.acl_digest() == original_digest
    finally:
        await r.acl_delrole(name)


async def test_management_decoded_replies_and_pipeline(decoded_r):
    r = decoded_r
    name = "valkey-py-test-pipeline-role"
    try:
        async with r.pipeline() as pipe:
            pipe.acl_setrole(name, "+get", "~data:*")
            pipe.acl_getrole(name)
            pipe.acl_roles()
            pipe.acl_digest()
            pipe.config_info("maxmemory")
            pipe.acl_delrole(name)
            result = await pipe.execute()
        assert result[0] is True
        assert result[1]["keys"] == "~data:*"
        assert name in result[2]
        assert isinstance(result[3], str)
        assert result[4][0]["name"] == "maxmemory"
        assert result[5] == 1
    finally:
        await r.acl_delrole(name)


async def test_config_info_patterns_and_metadata(r):
    configs = await r.config_info("maxmemory", "appendonly")
    by_name = {entry["name"]: entry for entry in configs}
    assert set(by_name) == {b"maxmemory", b"appendonly"}
    assert by_name[b"maxmemory"]["type"] == b"numeric"
    assert len(by_name[b"maxmemory"]["range"]) == 2
    assert by_name[b"appendonly"]["type"] == b"bool"
    assert isinstance(by_name[b"appendonly"]["flags"], list)
    assert await r.config_info("valkey-py-nonexistent-*") == []


async def test_hotkeys_tracking_and_reset(r):
    original = await r.config_get("hotkeys-*")
    try:
        await r.config_set("hotkeys-top-k", 16)
        await r.config_set("hotkeys-sampling-percentage", 100)
        await r.config_set("hotkeys-window-seconds", 1)
        assert await r.hotkeys_reset() is True
        assert await r.hotkeys_get() == []
        await r.set("tracked-hot-key", "value")
        deadline = time.monotonic() + 5
        entries = []
        while time.monotonic() < deadline:
            await r.get("tracked-hot-key")
            entries = await r.hotkeys_get()
            if any(entry["key"] == b"tracked-hot-key" for entry in entries):
                break
            await asyncio.sleep(0.02)
        entry = next(entry for entry in entries if entry["key"] == b"tracked-hot-key")
        assert entry["db"] == r.connection_pool.connection_kwargs.get("db", 0)
        assert entry["qps"] > 0
        assert await r.hotkeys_reset() is True
        assert await r.hotkeys_get() == []
    finally:
        for name, value in original.items():
            await r.config_set(name, value)
        await r.hotkeys_reset()


async def test_management_requires_names_and_patterns(r):
    with pytest.raises(DataError, match="role name"):
        await r.acl_delrole()
    with pytest.raises(DataError, match="pattern"):
        await r.config_info()
