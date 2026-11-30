import socket
import threading
from contextlib import contextmanager

import pytest

from valkey._parsers import (
    _AsyncRESP2Parser,
    _AsyncRESP3Parser,
    _RESP2Parser,
    _RESP3Parser,
)
from valkey.asyncio.cluster import ClusterParser as AsyncClusterParser
from valkey.asyncio.connection import Connection as AsyncConnection
from valkey.cluster import ClusterParser
from valkey.connection import Connection
from valkey.exceptions import (
    AskError,
    ClusterDownError,
    MovedError,
    ResponseError,
    TryAgainError,
)
from valkey.utils import LIBVALKEY_AVAILABLE

ERRORS = [
    ("CLUSTERDOWN The cluster is down", ClusterDownError),
    ("MOVED 3999 127.0.0.1:6381", MovedError),
    ("ASK 3999 127.0.0.1:6381", AskError),
    ("TRYAGAIN Multiple keys request during rehashing of slot", TryAgainError),
]


@pytest.mark.parametrize(
    "cluster_parser,resp3_parser",
    [(ClusterParser, _RESP3Parser), (AsyncClusterParser, _AsyncRESP3Parser)],
)
@pytest.mark.parametrize("response,exception_class", ERRORS)
def test_resp3_switch_keeps_cluster_errors(
    cluster_parser, resp3_parser, response, exception_class
):
    # What Connection.on_connect does when protocol=3 replaces a RESP2 parser.
    parser = resp3_parser(socket_read_size=65536)
    parser.EXCEPTION_CLASSES = cluster_parser.EXCEPTION_CLASSES

    assert type(parser.parse_error(response)) is exception_class


@pytest.mark.parametrize(
    "parser_class",
    [_RESP2Parser, _RESP3Parser, _AsyncRESP2Parser, _AsyncRESP3Parser],
)
def test_plain_parser_does_not_map_cluster_errors(parser_class):
    parser = parser_class(socket_read_size=65536)

    assert type(parser.parse_error("CLUSTERDOWN The cluster is down")) is ResponseError


def test_parse_error_still_works_on_the_class():
    assert type(ClusterParser.parse_error("MOVED 3999 127.0.0.1:6381")) is MovedError
    assert type(_RESP3Parser.parse_error("MOVED 3999 127.0.0.1:6381")) is ResponseError


def _read_command(reader):
    header = reader.readline()
    if not header:
        return None
    args = []
    for _ in range(int(header[1:])):
        length = int(reader.readline()[1:])
        args.append(reader.read(length + 2)[:-2].decode())
    return args


@contextmanager
def fake_server(error):
    """A minimal in-process RESP3 server.

    It answers HELLO with proto 3, any CLIENT command with +OK, and every other
    command with ``error``, so a real connection runs its own on_connect.
    """
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    listener.settimeout(10)

    def serve():
        try:
            conn, _ = listener.accept()
        except OSError:
            return
        with conn, conn.makefile("rb") as reader:
            while True:
                args = _read_command(reader)
                if args is None:
                    return
                name = args[0].upper()
                if name == "HELLO":
                    conn.sendall(b"%1\r\n$5\r\nproto\r\n:3\r\n")
                elif name == "CLIENT":
                    conn.sendall(b"+OK\r\n")
                else:
                    conn.sendall(f"-{error}\r\n".encode())

    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    try:
        yield listener.getsockname()[1]
    finally:
        listener.close()
        thread.join(5)


@pytest.mark.parametrize("response,exception_class", ERRORS)
def test_protocol_3_connection_keeps_cluster_errors(response, exception_class):
    with fake_server(response) as port:
        conn = Connection(
            host="127.0.0.1", port=port, protocol=3, parser_class=ClusterParser
        )
        try:
            conn.connect()
            if not LIBVALKEY_AVAILABLE:
                # on_connect swapped the RESP2 cluster parser for RESP3.
                assert isinstance(conn._parser, _RESP3Parser)
            conn.send_command("GET", "foo")
            with pytest.raises(ResponseError) as excinfo:
                conn.read_response()
        finally:
            conn.disconnect()

    assert type(excinfo.value) is exception_class


@pytest.mark.parametrize("response,exception_class", ERRORS)
async def test_async_protocol_3_connection_keeps_cluster_errors(
    response, exception_class
):
    with fake_server(response) as port:
        conn = AsyncConnection(
            host="127.0.0.1", port=port, protocol=3, parser_class=AsyncClusterParser
        )
        try:
            await conn.connect()
            if not LIBVALKEY_AVAILABLE:
                assert isinstance(conn._parser, _AsyncRESP3Parser)
            await conn.send_command("GET", "foo")
            with pytest.raises(ResponseError) as excinfo:
                await conn.read_response()
        finally:
            await conn.disconnect()

    assert type(excinfo.value) is exception_class
