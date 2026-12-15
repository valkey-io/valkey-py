import asyncio
import socket

import pytest

import valkey.asyncio
from valkey.asyncio.retry import Retry
from valkey.asyncio.sentinel import SentinelManagedConnection
from valkey.backoff import NoBackoff
from valkey.exceptions import ConnectionError, ResponseError

from .compat import mock

pytestmark = pytest.mark.asyncio


async def test_connect_retry_on_timeout_error(connect_args):
    """Test that the _connect function is retried in case of a timeout"""
    connection_pool = mock.AsyncMock()
    connection_pool.get_master_address = mock.AsyncMock(
        return_value=(connect_args["host"], connect_args["port"])
    )
    conn = SentinelManagedConnection(
        retry_on_timeout=True,
        retry=Retry(NoBackoff(), 3),
        connection_pool=connection_pool,
    )
    origin_connect = conn._connect
    conn._connect = mock.AsyncMock()

    async def mock_connect():
        # connect only on the last retry
        if conn._connect.call_count <= 2:
            raise socket.timeout
        else:
            return await origin_connect()

    conn._connect.side_effect = mock_connect
    await conn.connect()
    assert conn._connect.call_count == 3
    await conn.disconnect()


async def test_replica_rotation_continues_on_timeout_and_closes_generator():
    async def rotate_slaves():
        for host in ("replica-1", "replica-2", "replica-3"):
            yield (host, 6379)

    rotator = rotate_slaves()
    pool = mock.Mock(
        is_master=False, check_connection=False, rotate_slaves=lambda: rotator
    )
    conn = SentinelManagedConnection(connection_pool=pool, retry=Retry(NoBackoff(), 0))
    conn._connect = mock.AsyncMock(side_effect=[asyncio.TimeoutError, None])
    conn.on_connect = mock.AsyncMock()

    await conn.connect()
    assert (conn.host, conn.port) == ("replica-2", 6379)
    assert rotator.ag_frame is None


DEMOTION_ERROR = (
    "UNBLOCKED force unblock from blocking operation, "
    "instance state changed (master -> replica?)"
)


async def _demoted_master_connection(connect_args):
    connection_pool = mock.AsyncMock()
    connection_pool.get_master_address = mock.AsyncMock(
        return_value=(connect_args["host"], connect_args["port"])
    )
    connection_pool.is_master = True
    connection_pool.check_connection = False
    conn = SentinelManagedConnection(connection_pool=connection_pool)
    await conn.connect()
    return conn


async def test_unblocked_by_demotion_is_a_connection_error(connect_args):
    """
    Mirror of the sync test: a master demoted to a replica unblocks blocked
    clients with UNBLOCKED and closes the connection, which means the same as
    READONLY for a master connection.
    """
    conn = await _demoted_master_connection(connect_args)
    try:
        await conn.send_command("PING")
        with mock.patch.object(
            conn._parser,
            "read_response",
            return_value=ResponseError(DEMOTION_ERROR),
        ):
            with pytest.raises(ConnectionError) as e:
                await conn.read_response()
        assert str(e.value) == "The previous master is now a slave"
        assert not conn.is_connected
    finally:
        await conn.disconnect()


async def test_unblocked_by_demotion_on_a_replica_connection_is_raised(
    connect_args,
):
    conn = await _demoted_master_connection(connect_args)
    conn.connection_pool.is_master = False
    try:
        await conn.send_command("PING")
        with mock.patch.object(
            conn._parser,
            "read_response",
            return_value=ResponseError(DEMOTION_ERROR),
        ):
            with pytest.raises(ResponseError) as e:
                await conn.read_response()
        assert not isinstance(e.value, ConnectionError)
        assert conn.is_connected
    finally:
        await conn.disconnect()


@pytest.mark.onlynoncluster
async def test_client_unblock_error_is_not_a_demotion(connect_args):
    """
    Mirror of the sync test: CLIENT UNBLOCK ... ERROR also answers UNBLOCKED,
    with another message. The server did not change role, so the error must
    reach the caller.
    """
    conn = await _demoted_master_connection(connect_args)
    admin = valkey.asyncio.Valkey(host=connect_args["host"], port=connect_args["port"])
    try:
        await conn.send_command("CLIENT", "ID")
        client_id = await conn.read_response()
        await conn.send_command("BLPOP", "valkey-py:unblocked-test", 5)
        unblocked = False
        for _ in range(50):
            if await admin.client_unblock(client_id, error=True):
                unblocked = True
                break
            await asyncio.sleep(0.01)
        assert unblocked
        with pytest.raises(ResponseError) as e:
            await conn.read_response()
        assert str(e.value).startswith("UNBLOCKED client unblocked")
        assert not isinstance(e.value, ConnectionError)
    finally:
        await admin.aclose()
        await conn.disconnect()
