import pytest

from tests.conftest import skip_if_server_version_lt
from valkey.exceptions import DataError

pytestmark = skip_if_server_version_lt("9.2.0")


@pytest.fixture
def stream(r):
    r.xadd("stream", {"value": "one"}, id="1-0")
    r.xadd("stream", {"value": "two"}, id="2-0")
    for group in ("first", "second"):
        r.xgroup_create("stream", group, id="0")
        r.xreadgroup(group, "consumer", {"stream": ">"})
    return "stream"


@pytest.mark.parametrize("policy", ["KEEPREF", "DELREF", "ACKED"])
def test_xackdel_reference_policies(r, stream, policy):
    expected = 2 if policy == "ACKED" else 1
    assert r.xackdel(stream, "first", "1-0", "9-0", ref_policy=policy) == [
        expected,
        -1,
    ]
    assert r.xpending(stream, "first")["pending"] == 1
    assert r.xpending(stream, "second")["pending"] == (1 if policy == "DELREF" else 2)
    assert r.xlen(stream) == (2 if policy == "ACKED" else 1)
    if policy == "ACKED":
        assert r.xackdel(stream, "second", "1-0", ref_policy=policy) == [1]
        assert r.xlen(stream) == 1


@pytest.mark.parametrize("policy", ["KEEPREF", "DELREF", "ACKED"])
def test_xdelex_reference_policies(r, stream, policy):
    expected = 2 if policy == "ACKED" else 1
    assert r.xdelex(stream, "1-0", "9-0", ref_policy=policy) == [expected, -1]
    for group in ("first", "second"):
        assert r.xpending(stream, group)["pending"] == (1 if policy == "DELREF" else 2)
    assert r.xlen(stream) == (2 if policy == "ACKED" else 1)
    if policy == "ACKED":
        r.xack(stream, "first", "1-0")
        r.xack(stream, "second", "1-0")
        assert r.xdelex(stream, "1-0", ref_policy=policy) == [1]


def test_stream_delete_defaults_and_pipeline(r, stream):
    with r.pipeline() as pipe:
        pipe.xackdel(stream, "first", "1-0")
        pipe.xdelex(stream, "2-0")
        assert pipe.execute() == [[1], [1]]
    assert r.xlen(stream) == 0
    assert r.xpending(stream, "second")["pending"] == 2
    assert r.xdelex("missing", "1-0") == [-1]


@pytest.mark.parametrize("method", ["xackdel", "xdelex"])
@pytest.mark.parametrize("policy", ["keepref", "INVALID", None])
def test_stream_delete_rejects_invalid_policy(r, method, policy):
    args = ("stream", "group", "1-0") if method == "xackdel" else ("stream", "1-0")
    with pytest.raises(DataError, match="ref_policy"):
        getattr(r, method)(*args, ref_policy=policy)


@pytest.mark.parametrize("method", ["xackdel", "xdelex"])
def test_stream_delete_requires_ids(r, method):
    args = ("stream", "group") if method == "xackdel" else ("stream",)
    with pytest.raises(DataError, match="ID"):
        getattr(r, method)(*args)
