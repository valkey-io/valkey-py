import pytest
import pytest_asyncio

from tests.conftest import skip_if_server_version_lt
from valkey.exceptions import DataError

pytestmark = skip_if_server_version_lt("9.2.0")


@pytest_asyncio.fixture
async def stream(r):
    await r.xadd("stream", {"value": "one"}, id="1-0")
    await r.xadd("stream", {"value": "two"}, id="2-0")
    for group in ("first", "second"):
        await r.xgroup_create("stream", group, id="0")
        await r.xreadgroup(group, "consumer", {"stream": ">"})
    return "stream"


@pytest.mark.parametrize("policy", ["KEEPREF", "DELREF", "ACKED"])
async def test_xackdel_reference_policies(r, stream, policy):
    expected = 2 if policy == "ACKED" else 1
    assert await r.xackdel(stream, "first", "1-0", "9-0", ref_policy=policy) == [
        expected,
        -1,
    ]
    assert (await r.xpending(stream, "first"))["pending"] == 1
    assert (await r.xpending(stream, "second"))["pending"] == (
        1 if policy == "DELREF" else 2
    )
    assert await r.xlen(stream) == (2 if policy == "ACKED" else 1)
    if policy == "ACKED":
        assert await r.xackdel(stream, "second", "1-0", ref_policy=policy) == [1]
        assert await r.xlen(stream) == 1


@pytest.mark.parametrize("policy", ["KEEPREF", "DELREF", "ACKED"])
async def test_xdelex_reference_policies(r, stream, policy):
    expected = 2 if policy == "ACKED" else 1
    assert await r.xdelex(stream, "1-0", "9-0", ref_policy=policy) == [expected, -1]
    for group in ("first", "second"):
        assert (await r.xpending(stream, group))["pending"] == (
            1 if policy == "DELREF" else 2
        )
    assert await r.xlen(stream) == (2 if policy == "ACKED" else 1)
    if policy == "ACKED":
        await r.xack(stream, "first", "1-0")
        await r.xack(stream, "second", "1-0")
        assert await r.xdelex(stream, "1-0", ref_policy=policy) == [1]


async def test_stream_delete_defaults_and_pipeline(r, stream):
    async with r.pipeline() as pipe:
        pipe.xackdel(stream, "first", "1-0")
        pipe.xdelex(stream, "2-0")
        assert await pipe.execute() == [[1], [1]]
    assert await r.xlen(stream) == 0
    assert (await r.xpending(stream, "second"))["pending"] == 2
    assert await r.xdelex("missing", "1-0") == [-1]


@pytest.mark.parametrize("method", ["xackdel", "xdelex"])
@pytest.mark.parametrize("policy", ["keepref", "INVALID", None])
async def test_stream_delete_rejects_invalid_policy(r, method, policy):
    args = ("stream", "group", "1-0") if method == "xackdel" else ("stream", "1-0")
    with pytest.raises(DataError, match="ref_policy"):
        await getattr(r, method)(*args, ref_policy=policy)


@pytest.mark.parametrize("method", ["xackdel", "xdelex"])
async def test_stream_delete_requires_ids(r, method):
    args = ("stream", "group") if method == "xackdel" else ("stream",)
    with pytest.raises(DataError, match="ID"):
        await getattr(r, method)(*args)
