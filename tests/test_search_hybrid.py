import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

import valkey
import valkey.asyncio
from valkey.commands.search import AsyncSearch, Search
from valkey.commands.search.aggregation import AggregateResult, Cursor, Desc
from valkey.commands.search.hybrid import HybridRequest


def _make_search(async_client=False, protocol=2, return_value=None):
    spec = valkey.asyncio.Valkey if async_client else valkey.Valkey
    client = MagicMock(spec=spec)
    client.connection_pool = MagicMock()
    client.connection_pool.connection_kwargs = {"protocol": protocol}
    if async_client:
        client.execute_command = AsyncMock(return_value=return_value)
        return AsyncSearch(client, index_name="idx"), client
    client.execute_command.return_value = return_value
    return Search(client, index_name="idx"), client


def test_hybrid_request_rrf_and_clause_order():
    vec = b"\x00\x00\x80?"
    req = (
        HybridRequest()
        .search("@title:shoes", scorer="BM25STD", yield_score_as="text_score")
        .vsim(
            "embedding", "vec", k=20, ef_runtime=50, shard_k_ratio=0.5,
            filter="@brand:{acme}", policy="BATCHES", batch_size=32, yield_score_as="vec_score",
        )
        .combine_rrf(constant=60, window=100, yield_score_as="score")
        .dialect(2)
        .load("@title", "@price")
        .timeout(500)
        .cursor(count=5, max_idle=2)
        .filter("@price < 100")
        .apply(discounted="@price * 0.9")
        .sort_by(Desc("@score"))
        .limit(0, 10)
    )
    assert req.build_args(query_params={"vec": vec}) == [
        "SEARCH", "@title:shoes", "SCORER", "BM25STD", "YIELD_SCORE_AS", "text_score",
        "VSIM", "@embedding", "$vec",
        "KNN", "6", "K", "20", "EF_RUNTIME", "50", "SHARD_K_RATIO", "0.5",
        "FILTER", "5", "@brand:{acme}", "POLICY", "BATCHES", "BATCH_SIZE", "32",
        "YIELD_SCORE_AS", "vec_score",
        "COMBINE", "RRF", "6", "CONSTANT", "60", "WINDOW", "100", "YIELD_SCORE_AS", "score",
        "DIALECT", 2, "LOAD", "2", "@title", "@price", "PARAMS", 2, "vec", vec,
        "TIMEOUT", "500", "WITHCURSOR", "COUNT", "5", "MAXIDLE", "2000",
        "FILTER", "@price < 100", "APPLY", "@price * 0.9", "AS", "discounted",
        "SORTBY", "2", "@score", "DESC", "LIMIT", "0", "10",
    ]


def test_hybrid_request_combine_linear_and_function():
    lin = (
        HybridRequest().search("*")
        .vsim("@v", "$q", filter="@cat:{a}", policy="ADHOC")
        .combine_linear(alpha=0.3, beta=0.7, window=50)
        .load()
    )
    assert lin.build_args() == [
        "SEARCH", "*", "VSIM", "@v", "$q", "FILTER", "3", "@cat:{a}", "POLICY", "ADHOC",
        "COMBINE", "LINEAR", "6", "ALPHA", "0.3", "BETA", "0.7", "WINDOW", "50", "LOAD", "*",
    ]
    fn = HybridRequest().search("*").vsim("@v", "$q").combine_function("@a + @b", yield_score_as="s")
    assert fn.build_args() == [
        "SEARCH", "*", "VSIM", "@v", "$q", "COMBINE", "FUNCTION", "4", "EXPR", "@a + @b", "YIELD_SCORE_AS", "s",
    ]


def test_hybrid_request_validation():
    with pytest.raises(ValueError):
        HybridRequest().search("*").build_args()
    with pytest.raises(ValueError):
        HybridRequest().vsim("@v", "$q").build_args()
    with pytest.raises(ValueError):
        HybridRequest().vsim("@v", "$q", policy="ADHOC")
    with pytest.raises(ValueError):
        HybridRequest().vsim("@v", "$q", filter="@a:{1}", batch_size=10)


def test_sync_hybrid_resp2_resp3_and_cursor():
    req = HybridRequest().search("*").vsim("@v", "$q").cursor(count=2)
    ft, client = _make_search(protocol=2, return_value=[[1, [b"id", b"doc1"]], 42])
    res = ft.hybrid(req, query_params={"q": b"\x00\x00"})
    assert isinstance(res, AggregateResult) and res.rows == [[b"id", b"doc1"]]
    assert isinstance(res.cursor, Cursor) and res.cursor.cid == 42
    assert client.execute_command.call_args.args[:2] == ("FT.HYBRID", "idx")

    client.execute_command.return_value = [[1, [b"id", b"doc2"]], 0]
    res2 = ft.hybrid(res.cursor)
    assert res2.rows == [[b"id", b"doc2"]] and res2.cursor.cid == 0
    assert client.execute_command.call_args.args == ("FT.CURSOR", "READ", "idx", "42")

    ft3, _ = _make_search(protocol=3, return_value={"results": []})
    assert ft3.hybrid(HybridRequest().search("*").vsim("@v", "$q")) == {"results": []}
    with pytest.raises(ValueError):
        ft.hybrid("bad")


def test_async_hybrid_resp2_resp3_and_cursor():
    async def _run():
        req = HybridRequest().search("*").vsim("@v", "$q").cursor(count=2)
        ft, client = _make_search(async_client=True, protocol=2, return_value=[[1, [b"id", b"doc1"]], 7])
        res = await ft.hybrid(req, query_params={"q": b"\x01\x02"})
        assert isinstance(res, AggregateResult) and res.rows == [[b"id", b"doc1"]] and res.cursor.cid == 7

        client.execute_command.return_value = [[1, [b"id", b"doc2"]], 0]
        res2 = await ft.hybrid(res.cursor)
        assert res2.rows == [[b"id", b"doc2"]]
        assert client.execute_command.call_args.args == ("FT.CURSOR", "READ", "idx", "7")

        ft3, _ = _make_search(async_client=True, protocol=3, return_value={"results": []})
        assert await ft3.hybrid(HybridRequest().search("*").vsim("@v", "$q")) == {"results": []}

    asyncio.run(_run())
