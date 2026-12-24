import asyncio
from unittest.mock import AsyncMock, MagicMock

import valkey
import valkey.asyncio
from valkey.commands.search import AsyncSearch, Search
from valkey.commands.search.aggregation import AggregateRequest, Cursor
from valkey.commands.search.query import Query


def _make_sync_client(protocol=2):
    client = MagicMock(spec=valkey.Valkey)
    client.connection_pool = MagicMock()
    client.connection_pool.connection_kwargs = {"protocol": protocol}
    return client


def _make_async_client(protocol=2):
    client = MagicMock(spec=valkey.asyncio.Valkey)
    client.connection_pool = MagicMock()
    client.connection_pool.connection_kwargs = {"protocol": protocol}
    client.execute_command = AsyncMock()
    return client


def test_query_cursor_args():
    q = Query("*").cursor()
    assert q.get_args() == ["*", "WITHCURSOR", "LIMIT", 0, 10]

    q_opts = Query("@title:valkey").cursor(count=50, max_idle=5000)
    assert q_opts.get_args() == [
        "@title:valkey",
        "WITHCURSOR",
        "COUNT",
        50,
        "MAXIDLE",
        5000,
        "LIMIT",
        0,
        10,
    ]


def test_sync_search_with_cursor_and_read():
    client = _make_sync_client(protocol=2)
    client.execute_command.side_effect = [
        [[2, b"doc1", [b"title", b"hello"]], 42],
        [[2, b"doc2", [b"title", b"world"]], 0],
    ]
    search = Search(client, index_name="idx")

    res1 = search.search(Query("*").cursor(count=1, max_idle=1000))
    assert client.execute_command.call_args_list[0].args == (
        "FT.SEARCH",
        "idx",
        "*",
        "WITHCURSOR",
        "COUNT",
        1,
        "MAXIDLE",
        1000,
        "LIMIT",
        0,
        10,
    )
    assert res1.total == 2
    assert len(res1.docs) == 1
    assert res1.docs[0].id == "doc1"
    assert isinstance(res1.cursor, Cursor)
    assert res1.cursor.cid == 42

    res2 = search.search(res1.cursor)
    assert client.execute_command.call_args_list[1].args == (
        "FT.CURSOR",
        "READ",
        "idx",
        "42",
    )
    assert res2.docs[0].id == "doc2"
    assert res2.cursor is res1.cursor
    assert res2.cursor.cid == 0


def test_sync_search_cursor_resp3_passthrough():
    client = _make_sync_client(protocol=3)
    raw = {"results": [], "cursor": 7}
    client.execute_command.return_value = raw
    search = Search(client, index_name="idx")

    assert search.search(Query("*").cursor(count=5)) is raw


def test_sync_cursor_del():
    client = _make_sync_client()
    client.execute_command.return_value = b"OK"
    search = Search(client, index_name="idx")

    assert search.cursor_del(Cursor(99)) == b"OK"
    client.execute_command.assert_called_with("FT.CURSOR", "DEL", "idx", 99)

    assert search.cursor_del(100) == b"OK"
    client.execute_command.assert_called_with("FT.CURSOR", "DEL", "idx", 100)


def test_async_search_with_cursor_and_cursor_del():
    async def _run():
        client = _make_async_client(protocol=2)
        client.execute_command.side_effect = [
            [[1, b"doc1", [b"title", b"async"]], 17],
            [[1, b"doc2", [b"title", b"next"]], 0],
            b"OK",
        ]
        search = AsyncSearch(client, index_name="idx")

        res1 = await search.search(Query("*").cursor(count=1))
        assert res1.cursor.cid == 17
        assert res1.docs[0].id == "doc1"

        res2 = await search.search(res1.cursor)
        assert res2.cursor.cid == 0
        assert res2.docs[0].id == "doc2"

        del_res = await search.cursor_del(17)
        assert del_res == b"OK"
        assert client.execute_command.call_args_list[2].args == (
            "FT.CURSOR",
            "DEL",
            "idx",
            17,
        )

    asyncio.run(_run())


def test_aggregate_request_add_scores():
    req = AggregateRequest("*").add_scores()
    assert req.build_args() == ["*", "ADDSCORES"]
