import os
import re
import threading
import time
from contextlib import closing
from queue import Empty, Full, LifoQueue
from threading import Thread
from unittest import mock

import pytest

import valkey
from valkey._parsers.url_parser import to_bool
from valkey.utils import SSL_AVAILABLE

from .conftest import _get_client, skip_if_server_version_lt
from .test_pubsub import wait_for_message


class DummyConnection:
    description_format = "DummyConnection<>"

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.pid = os.getpid()

    def connect(self):
        pass

    def can_read(self):
        return False


class TestConnectionPool:
    def get_pool(
        self,
        connection_kwargs=None,
        max_connections=None,
        connection_class=valkey.Connection,
    ):
        connection_kwargs = connection_kwargs or {}
        pool = valkey.ConnectionPool(
            connection_class=connection_class,
            max_connections=max_connections,
            **connection_kwargs,
        )
        return pool

    def test_connection_creation(self):
        connection_kwargs = {"foo": "bar", "biz": "baz"}
        pool = self.get_pool(
            connection_kwargs=connection_kwargs, connection_class=DummyConnection
        )
        connection = pool.get_connection("_")
        assert isinstance(connection, DummyConnection)
        assert connection.kwargs == connection_kwargs

    def test_closing(self):
        connection_kwargs = {"foo": "bar", "biz": "baz"}
        pool = valkey.ConnectionPool(
            connection_class=DummyConnection,
            max_connections=None,
            **connection_kwargs,
        )
        with closing(pool):
            pass

    def test_multiple_connections(self, master_host):
        connection_kwargs = {"host": master_host[0], "port": master_host[1]}
        pool = self.get_pool(connection_kwargs=connection_kwargs)
        c1 = pool.get_connection("_")
        c2 = pool.get_connection("_")
        assert c1 != c2

    def test_max_connections(self, master_host):
        connection_kwargs = {"host": master_host[0], "port": master_host[1]}
        pool = self.get_pool(max_connections=2, connection_kwargs=connection_kwargs)
        pool.get_connection("_")
        pool.get_connection("_")
        with pytest.raises(valkey.ConnectionError):
            pool.get_connection("_")

    def test_reuse_previously_released_connection(self, master_host):
        connection_kwargs = {"host": master_host[0], "port": master_host[1]}
        pool = self.get_pool(connection_kwargs=connection_kwargs)
        c1 = pool.get_connection("_")
        pool.release(c1)
        c2 = pool.get_connection("_")
        assert c1 == c2

    @pytest.mark.timeout(5)
    @pytest.mark.parametrize(
        "method, args",
        [
            ("get_connection", ("_",)),
            ("disconnect", ()),
            ("flush_cache", ()),
            ("delete_command_from_cache", ("GET",)),
            ("invalidate_key_from_cache", ("foo",)),
        ],
    )
    def test_pubsub_finalized_while_pool_is_locked(self, method, args):
        """
        Garbage collection can run PubSub.__del__, which releases a connection,
        in the thread that is already holding the pool's lock.
        """
        pubsubs = []

        def finalize():
            # don't rely on dropping the last reference, as PyPy doesn't
            # finalize objects immediately
            while pubsubs:
                pubsubs.pop().__del__()

        class FinalizingConnection(DummyConnection):
            def __init__(self, **kwargs):
                super().__init__(**kwargs)
                finalize()

            def disconnect(self, *args):
                finalize()

            flush_cache = disconnect
            delete_command_from_cache = disconnect
            invalidate_key_from_cache = disconnect

            def deregister_connect_callback(self, callback):
                pass

        pool = self.get_pool(connection_class=FinalizingConnection)
        connection = pool.get_connection("_")
        pool.get_connection("_")
        pubsubs.append(valkey.client.PubSub(pool))
        pubsubs[0].connection = connection

        getattr(pool, method)(*args)

        assert not pubsubs
        assert pool._available_connections == [connection]
        assert connection not in pool._in_use_connections

    @pytest.mark.timeout(5)
    @pytest.mark.parametrize("holder_kind", ["pubsub", "pipeline", "client"])
    def test_two_pools_cross_finalizer_no_deadlock(self, holder_kind):
        """
        Thread 1 holding pool A's lock while finalizing an object tied to
        pool B, and thread 2 doing the reverse, must not AB-BA deadlock.
        """
        barrier = threading.Barrier(2)
        pending: dict[str, list] = {"a": [], "b": []}

        class CrossFinalizingConnection(DummyConnection):
            def __init__(self, target_key=None, **kwargs):
                super().__init__(**kwargs)
                if target_key is not None and pending[target_key]:
                    barrier.wait(timeout=2)
                    while pending[target_key]:
                        pending[target_key].pop().__del__()

            def disconnect(self, *args):
                pass

            def deregister_connect_callback(self, callback):
                pass

        pool_a = self.get_pool(
            connection_class=CrossFinalizingConnection,
            connection_kwargs={"target_key": "b"},
        )
        pool_b = self.get_pool(
            connection_class=CrossFinalizingConnection,
            connection_kwargs={"target_key": "a"},
        )
        conn_a = pool_a.get_connection("_")
        conn_b = pool_b.get_connection("_")

        def make_holder(pool, conn):
            if holder_kind == "pubsub":
                obj = valkey.client.PubSub(pool)
                obj.connection = conn
                return obj
            if holder_kind == "pipeline":
                obj = valkey.client.Pipeline(pool, {}, True, None)
                obj.connection = conn
                return obj
            obj = valkey.Valkey(connection_pool=pool, single_connection_client=False)
            obj.connection = conn
            return obj

        pending["a"].append(make_holder(pool_a, conn_a))
        pending["b"].append(make_holder(pool_b, conn_b))

        errors: list[BaseException] = []

        def run(pool):
            try:
                pool.get_connection("_")
            except BaseException as exc:
                errors.append(exc)

        t1 = Thread(target=run, args=(pool_a,), daemon=True)
        t2 = Thread(target=run, args=(pool_b,), daemon=True)
        t1.start()
        t2.start()
        t1.join(timeout=1.5)
        t2.join(timeout=1.5)

        assert not t1.is_alive() and not t2.is_alive(), "AB-BA deadlock across pools"
        assert not errors
        assert conn_a in pool_a._available_connections
        assert conn_b in pool_b._available_connections

    @pytest.mark.timeout(10)
    def test_fork_reset_finalizer_does_not_stall(self):
        """
        Finalizing a PubSub during post-fork _checkpid()/reset() must not
        re-enter _checkpid() and stall for 5 seconds on _fork_lock.
        """
        pubsubs = []

        class ParentConnection(DummyConnection):
            def disconnect(self, *args):
                pass

            def deregister_connect_callback(self, callback):
                pass

        pool = self.get_pool(connection_class=ParentConnection)
        conn = pool.get_connection("_")
        conn.pid = -1
        pubsub = valkey.client.PubSub(pool)
        pubsub.connection = conn
        pubsubs.append(pubsub)

        orig_reset = pool.reset

        def reset_with_gc():
            while pubsubs:
                pubsubs.pop().__del__()
            orig_reset()

        pool.reset = reset_with_gc
        pool.pid = -1  # simulate forked child

        start = time.monotonic()
        pool.get_connection("_")
        elapsed = time.monotonic() - start

        assert elapsed < 1.0, f"fork reset stalled for {elapsed:.2f}s"
        assert not pubsubs

    def test_repr_contains_db_info_tcp(self):
        connection_kwargs = {
            "host": "localhost",
            "port": 6379,
            "db": 1,
            "client_name": "test-client",
        }
        pool = self.get_pool(
            connection_kwargs=connection_kwargs, connection_class=valkey.Connection
        )
        expected = "host=localhost,port=6379,db=1,client_name=test-client"
        assert expected in repr(pool)

    def test_repr_contains_db_info_unix(self):
        connection_kwargs = {"path": "/abc", "db": 1, "client_name": "test-client"}
        pool = self.get_pool(
            connection_kwargs=connection_kwargs,
            connection_class=valkey.UnixDomainSocketConnection,
        )
        expected = "path=/abc,db=1,client_name=test-client"
        assert expected in repr(pool)


class TestBlockingConnectionPool:
    def get_pool(self, connection_kwargs=None, max_connections=10, timeout=20):
        connection_kwargs = connection_kwargs or {}
        pool = valkey.BlockingConnectionPool(
            connection_class=DummyConnection,
            max_connections=max_connections,
            timeout=timeout,
            **connection_kwargs,
        )
        return pool

    def test_connection_creation(self, master_host):
        connection_kwargs = {
            "foo": "bar",
            "biz": "baz",
            "host": master_host[0],
            "port": master_host[1],
        }
        pool = self.get_pool(connection_kwargs=connection_kwargs)
        connection = pool.get_connection("_")
        assert isinstance(connection, DummyConnection)
        assert connection.kwargs == connection_kwargs

    def test_multiple_connections(self, master_host):
        connection_kwargs = {"host": master_host[0], "port": master_host[1]}
        pool = self.get_pool(connection_kwargs=connection_kwargs)
        c1 = pool.get_connection("_")
        c2 = pool.get_connection("_")
        assert c1 != c2

    def test_connection_pool_blocks_until_timeout(self, master_host):
        "When out of connections, block for timeout seconds, then raise"
        connection_kwargs = {"host": master_host[0], "port": master_host[1]}
        pool = self.get_pool(
            max_connections=1, timeout=0.1, connection_kwargs=connection_kwargs
        )
        pool.get_connection("_")

        start = time.time()
        with pytest.raises(valkey.ConnectionError):
            pool.get_connection("_")
        # we should have waited at least 0.1 seconds
        assert time.time() - start >= 0.1

    def test_connection_pool_blocks_until_conn_available(self, master_host):
        """
        When out of connections, block until another connection is released
        to the pool
        """
        connection_kwargs = {"host": master_host[0], "port": master_host[1]}
        pool = self.get_pool(
            max_connections=1, timeout=2, connection_kwargs=connection_kwargs
        )
        c1 = pool.get_connection("_")

        def target():
            time.sleep(0.1)
            pool.release(c1)

        start = time.time()
        Thread(target=target).start()
        pool.get_connection("_")
        assert time.time() - start >= 0.1

    def test_reuse_previously_released_connection(self, master_host):
        connection_kwargs = {"host": master_host[0], "port": master_host[1]}
        pool = self.get_pool(connection_kwargs=connection_kwargs)
        c1 = pool.get_connection("_")
        pool.release(c1)
        c2 = pool.get_connection("_")
        assert c1 == c2

    @pytest.mark.timeout(5)
    @pytest.mark.parametrize("holder_kind", ["pubsub", "pipeline", "client"])
    def test_finalized_while_queue_locked(self, holder_kind):
        """
        BlockingConnectionPool must not deadlock on LifoQueue's non-reentrant
        mutex when garbage collection finalizes a holder inside Queue._get().
        """
        garbage = []

        class SafeConnection(DummyConnection):
            def disconnect(self, *args):
                pass

            def deregister_connect_callback(self, callback):
                pass

        class FinalizingQueue(LifoQueue):
            def _get(self):
                while garbage:
                    garbage.pop().__del__()
                return super()._get()

        pool = valkey.BlockingConnectionPool(
            max_connections=2,
            timeout=2,
            connection_class=SafeConnection,
            queue_class=FinalizingQueue,
        )
        conn = pool.get_connection("_")

        if holder_kind == "pubsub":
            holder = valkey.client.PubSub(pool)
            holder.connection = conn
        elif holder_kind == "pipeline":
            holder = valkey.client.Pipeline(pool, {}, True, None)
            holder.connection = conn
        else:
            holder = valkey.Valkey(connection_pool=pool, single_connection_client=False)
            holder.connection = conn
        garbage.append(holder)

        result: list = []
        errors: list[BaseException] = []

        def worker():
            try:
                result.append(pool.get_connection("_"))
            except BaseException as exc:
                errors.append(exc)

        t = Thread(target=worker, daemon=True)
        t.start()
        t.join(timeout=1.5)

        assert not t.is_alive(), "BlockingConnectionPool deadlocked on queue lock"
        assert not errors
        assert len(result) == 1
        assert not garbage
        # The finalized connection must be returned and reusable without leaking a slot.
        reused = pool.get_connection("_")
        assert reused is conn

    @pytest.mark.timeout(5)
    @pytest.mark.parametrize("use_custom_queue", [False, True])
    def test_finalizer_wakes_blocked_waiter(self, use_custom_queue):
        """
        A thread blocked in BlockingConnectionPool.get_connection() must wake
        promptly when another thread releases the sole connection via __del__.
        """

        class SafeConnection(DummyConnection):
            def disconnect(self, *args):
                pass

            def deregister_connect_callback(self, callback):
                pass

        class CustomDuckQueue:
            """Minimal non-queue.Queue implementation supporting get/put_nowait."""

            def __init__(self, maxsize=0):
                self._maxsize = maxsize
                self._items = []
                self._cond = threading.Condition(threading.Lock())

            def put_nowait(self, item):
                with self._cond:
                    if self._maxsize > 0 and len(self._items) >= self._maxsize:
                        raise Full
                    self._items.append(item)
                    self._cond.notify()

            def get(self, block=True, timeout=None):
                with self._cond:
                    if not self._items:
                        if not block:
                            raise Empty
                        self._cond.wait(timeout=timeout)
                        if not self._items:
                            raise Empty
                    return self._items.pop()

        queue_cls = CustomDuckQueue if use_custom_queue else LifoQueue
        pool = valkey.BlockingConnectionPool(
            max_connections=1,
            timeout=3,
            connection_class=SafeConnection,
            queue_class=queue_cls,
        )
        conn = pool.get_connection("_")
        pubsub = valkey.client.PubSub(pool)
        pubsub.connection = conn

        entered = threading.Event()
        acquired: list = []
        errors: list[BaseException] = []

        def waiter():
            entered.set()
            try:
                acquired.append(pool.get_connection("_"))
            except BaseException as exc:
                errors.append(exc)

        t = Thread(target=waiter, daemon=True)
        t.start()
        entered.wait(timeout=1)
        time.sleep(0.05)

        start = time.monotonic()
        pubsub.__del__()
        t.join(timeout=1.5)
        elapsed = time.monotonic() - start

        assert not t.is_alive(), "Waiter remained blocked after finalizer release"
        assert not errors
        assert acquired == [conn]
        assert elapsed < 1.0

    @pytest.mark.timeout(10)
    def test_fork_reset_finalizer_does_not_stall_and_handles_foreign_pid(self):
        """
        Finalizing a parent-PID connection during or after post-fork reset on
        BlockingConnectionPool must neither stall 5s on _fork_lock nor raise Full.
        """
        disconnected = []

        class ParentConnection(DummyConnection):
            def disconnect(self, *args):
                disconnected.append(self)

            def deregister_connect_callback(self, callback):
                pass

        pool = valkey.BlockingConnectionPool(
            max_connections=1,
            timeout=2,
            connection_class=ParentConnection,
        )
        conn = pool.get_connection("_")
        conn.pid = -1
        pubsub = valkey.client.PubSub(pool)
        pubsub.connection = conn

        orig_reset = pool.reset
        triggered = []

        def reset_with_gc():
            if not triggered:
                triggered.append(True)
                pubsub.__del__()
            orig_reset()

        pool.reset = reset_with_gc
        pool.pid = -1  # simulate forked child

        start = time.monotonic()
        new_conn = pool.get_connection("_")
        elapsed = time.monotonic() - start

        assert elapsed < 1.0, f"fork reset stalled for {elapsed:.2f}s"
        assert new_conn is not conn

        # Also verify a post-reset foreign-PID finalizer does not raise queue.Full.
        stale = ParentConnection()
        stale.pid = -1
        stale_pubsub = valkey.client.PubSub(pool)
        stale_pubsub.connection = stale
        stale_pubsub.__del__()
        pool.release(new_conn)
        assert stale in disconnected

    def test_repr_contains_db_info_tcp(self):
        pool = valkey.ConnectionPool(
            host="localhost", port=6379, client_name="test-client"
        )
        expected = "host=localhost,port=6379,db=0,client_name=test-client"
        assert expected in repr(pool)

    def test_repr_contains_db_info_unix(self):
        pool = valkey.ConnectionPool(
            connection_class=valkey.UnixDomainSocketConnection,
            path="abc",
            client_name="test-client",
        )
        expected = "path=abc,db=0,client_name=test-client"
        assert expected in repr(pool)


class TestConnectionPoolURLParsing:
    def test_hostname(self):
        pool = valkey.ConnectionPool.from_url("valkey://my.host")
        assert pool.connection_class == valkey.Connection
        assert pool.connection_kwargs == {"host": "my.host"}

    def test_quoted_hostname(self):
        pool = valkey.ConnectionPool.from_url("valkey://my %2F host %2B%3D+")
        assert pool.connection_class == valkey.Connection
        assert pool.connection_kwargs == {"host": "my / host +=+"}

    def test_port(self):
        pool = valkey.ConnectionPool.from_url("valkey://localhost:6380")
        assert pool.connection_class == valkey.Connection
        assert pool.connection_kwargs == {"host": "localhost", "port": 6380}

    @skip_if_server_version_lt("6.0.0")
    def test_username(self):
        pool = valkey.ConnectionPool.from_url("valkey://myuser:@localhost")
        assert pool.connection_class == valkey.Connection
        assert pool.connection_kwargs == {"host": "localhost", "username": "myuser"}

    @skip_if_server_version_lt("6.0.0")
    def test_quoted_username(self):
        pool = valkey.ConnectionPool.from_url(
            "valkey://%2Fmyuser%2F%2B name%3D%24+:@localhost"
        )
        assert pool.connection_class == valkey.Connection
        assert pool.connection_kwargs == {
            "host": "localhost",
            "username": "/myuser/+ name=$+",
        }

    def test_password(self):
        pool = valkey.ConnectionPool.from_url("valkey://:mypassword@localhost")
        assert pool.connection_class == valkey.Connection
        assert pool.connection_kwargs == {"host": "localhost", "password": "mypassword"}

    def test_quoted_password(self):
        pool = valkey.ConnectionPool.from_url(
            "valkey://:%2Fmypass%2F%2B word%3D%24+@localhost"
        )
        assert pool.connection_class == valkey.Connection
        assert pool.connection_kwargs == {
            "host": "localhost",
            "password": "/mypass/+ word=$+",
        }

    @skip_if_server_version_lt("6.0.0")
    def test_username_and_password(self):
        pool = valkey.ConnectionPool.from_url("valkey://myuser:mypass@localhost")
        assert pool.connection_class == valkey.Connection
        assert pool.connection_kwargs == {
            "host": "localhost",
            "username": "myuser",
            "password": "mypass",
        }

    def test_db_as_argument(self):
        pool = valkey.ConnectionPool.from_url("valkey://localhost", db=1)
        assert pool.connection_class == valkey.Connection
        assert pool.connection_kwargs == {"host": "localhost", "db": 1}

    def test_db_in_path(self):
        pool = valkey.ConnectionPool.from_url("valkey://localhost/2", db=1)
        assert pool.connection_class == valkey.Connection
        assert pool.connection_kwargs == {"host": "localhost", "db": 2}

    def test_db_in_querystring(self):
        pool = valkey.ConnectionPool.from_url("valkey://localhost/2?db=3", db=1)
        assert pool.connection_class == valkey.Connection
        assert pool.connection_kwargs == {"host": "localhost", "db": 3}

    def test_extra_typed_querystring_options(self):
        pool = valkey.ConnectionPool.from_url(
            "valkey://localhost/2?socket_timeout=20&socket_connect_timeout=10"
            "&socket_keepalive=&retry_on_timeout=Yes&max_connections=10"
        )

        assert pool.connection_class == valkey.Connection
        assert pool.connection_kwargs == {
            "host": "localhost",
            "db": 2,
            "socket_timeout": 20.0,
            "socket_connect_timeout": 10.0,
            "retry_on_timeout": True,
        }
        assert pool.max_connections == 10

    def test_boolean_parsing(self):
        for expected, value in (
            (None, None),
            (None, ""),
            (False, 0),
            (False, "0"),
            (False, "f"),
            (False, "F"),
            (False, "False"),
            (False, "n"),
            (False, "N"),
            (False, "No"),
            (False, "off"),
            (False, "OFF"),
            (False, "Off"),
            (False, "disabled"),
            (False, "DISABLED"),
            (True, 1),
            (True, "1"),
            (True, "y"),
            (True, "Y"),
            (True, "Yes"),
        ):
            assert expected is to_bool(value)

    def test_client_name_in_querystring(self):
        pool = valkey.ConnectionPool.from_url(
            "valkey://location?client_name=test-client"
        )
        assert pool.connection_kwargs["client_name"] == "test-client"

    def test_invalid_extra_typed_querystring_options(self):
        with pytest.raises(ValueError):
            valkey.ConnectionPool.from_url(
                "valkey://localhost/2?socket_timeout=_&socket_connect_timeout=abc"
            )

    def test_extra_querystring_options(self):
        pool = valkey.ConnectionPool.from_url("valkey://localhost?a=1&b=2")
        assert pool.connection_class == valkey.Connection
        assert pool.connection_kwargs == {"host": "localhost", "a": "1", "b": "2"}

    def test_calling_from_subclass_returns_correct_instance(self):
        pool = valkey.BlockingConnectionPool.from_url("valkey://localhost")
        assert isinstance(pool, valkey.BlockingConnectionPool)

    def test_client_creates_connection_pool(self):
        r = valkey.Valkey.from_url("valkey://myhost")
        assert r.connection_pool.connection_class == valkey.Connection
        assert r.connection_pool.connection_kwargs == {"host": "myhost"}

    def test_invalid_scheme_raises_error(self):
        with pytest.raises(ValueError) as cm:
            valkey.ConnectionPool.from_url("localhost")
        assert str(cm.value) == (
            "Valkey URL must specify one of the following schemes "
            "['valkey', 'valkeys', 'redis', 'rediss', 'unix']"
        )

    def test_invalid_scheme_raises_error_when_double_slash_missing(self):
        with pytest.raises(ValueError) as cm:
            valkey.ConnectionPool.from_url("valkey:foo.bar.com:12345")
        assert str(cm.value) == (
            "Valkey URL must specify one of the following schemes "
            "['valkey', 'valkeys', 'redis', 'rediss', 'unix']"
        )


class TestBlockingConnectionPoolURLParsing:
    def test_extra_typed_querystring_options(self):
        pool = valkey.BlockingConnectionPool.from_url(
            "valkey://localhost/2?socket_timeout=20&socket_connect_timeout=10"
            "&socket_keepalive=&retry_on_timeout=Yes&max_connections=10&timeout=42"
        )

        assert pool.connection_class == valkey.Connection
        assert pool.connection_kwargs == {
            "host": "localhost",
            "db": 2,
            "socket_timeout": 20.0,
            "socket_connect_timeout": 10.0,
            "retry_on_timeout": True,
        }
        assert pool.max_connections == 10
        assert pool.timeout == 42.0

    def test_invalid_extra_typed_querystring_options(self):
        with pytest.raises(ValueError):
            valkey.BlockingConnectionPool.from_url(
                "valkey://localhost/2?timeout=_not_a_float_"
            )


class TestConnectionPoolUnixSocketURLParsing:
    def test_defaults(self):
        pool = valkey.ConnectionPool.from_url("unix:///socket")
        assert pool.connection_class == valkey.UnixDomainSocketConnection
        assert pool.connection_kwargs == {"path": "/socket"}

    @skip_if_server_version_lt("6.0.0")
    def test_username(self):
        pool = valkey.ConnectionPool.from_url("unix://myuser:@/socket")
        assert pool.connection_class == valkey.UnixDomainSocketConnection
        assert pool.connection_kwargs == {"path": "/socket", "username": "myuser"}

    @skip_if_server_version_lt("6.0.0")
    def test_quoted_username(self):
        pool = valkey.ConnectionPool.from_url(
            "unix://%2Fmyuser%2F%2B name%3D%24+:@/socket"
        )
        assert pool.connection_class == valkey.UnixDomainSocketConnection
        assert pool.connection_kwargs == {
            "path": "/socket",
            "username": "/myuser/+ name=$+",
        }

    def test_password(self):
        pool = valkey.ConnectionPool.from_url("unix://:mypassword@/socket")
        assert pool.connection_class == valkey.UnixDomainSocketConnection
        assert pool.connection_kwargs == {"path": "/socket", "password": "mypassword"}

    def test_quoted_password(self):
        pool = valkey.ConnectionPool.from_url(
            "unix://:%2Fmypass%2F%2B word%3D%24+@/socket"
        )
        assert pool.connection_class == valkey.UnixDomainSocketConnection
        assert pool.connection_kwargs == {
            "path": "/socket",
            "password": "/mypass/+ word=$+",
        }

    def test_quoted_path(self):
        pool = valkey.ConnectionPool.from_url(
            "unix://:mypassword@/my%2Fpath%2Fto%2F..%2F+_%2B%3D%24ocket"
        )
        assert pool.connection_class == valkey.UnixDomainSocketConnection
        assert pool.connection_kwargs == {
            "path": "/my/path/to/../+_+=$ocket",
            "password": "mypassword",
        }

    def test_db_as_argument(self):
        pool = valkey.ConnectionPool.from_url("unix:///socket", db=1)
        assert pool.connection_class == valkey.UnixDomainSocketConnection
        assert pool.connection_kwargs == {"path": "/socket", "db": 1}

    def test_db_in_querystring(self):
        pool = valkey.ConnectionPool.from_url("unix:///socket?db=2", db=1)
        assert pool.connection_class == valkey.UnixDomainSocketConnection
        assert pool.connection_kwargs == {"path": "/socket", "db": 2}

    def test_client_name_in_querystring(self):
        pool = valkey.ConnectionPool.from_url(
            "valkey://location?client_name=test-client"
        )
        assert pool.connection_kwargs["client_name"] == "test-client"

    def test_extra_querystring_options(self):
        pool = valkey.ConnectionPool.from_url("unix:///socket?a=1&b=2")
        assert pool.connection_class == valkey.UnixDomainSocketConnection
        assert pool.connection_kwargs == {"path": "/socket", "a": "1", "b": "2"}

    def test_connection_class_override(self):
        class MyConnection(valkey.UnixDomainSocketConnection):
            pass

        pool = valkey.ConnectionPool.from_url(
            "unix:///socket", connection_class=MyConnection
        )
        assert pool.connection_class == MyConnection


@pytest.mark.skipif(not SSL_AVAILABLE, reason="SSL not installed")
class TestSSLConnectionURLParsing:
    def test_host(self):
        pool = valkey.ConnectionPool.from_url("valkeys://my.host")
        assert pool.connection_class == valkey.SSLConnection
        assert pool.connection_kwargs == {"host": "my.host"}

    def test_connection_class_override(self):
        class MyConnection(valkey.SSLConnection):
            pass

        pool = valkey.ConnectionPool.from_url(
            "valkeys://my.host", connection_class=MyConnection
        )
        assert pool.connection_class == MyConnection

    def test_cert_reqs_options(self):
        import ssl

        class DummyConnectionPool(valkey.ConnectionPool):
            def get_connection(self, *args, **kwargs):
                return self.make_connection()

        pool = DummyConnectionPool.from_url("valkeys://?ssl_cert_reqs=none")
        assert pool.get_connection("_").cert_reqs == ssl.CERT_NONE

        pool = DummyConnectionPool.from_url("valkeys://?ssl_cert_reqs=optional")
        assert pool.get_connection("_").cert_reqs == ssl.CERT_OPTIONAL

        pool = DummyConnectionPool.from_url("valkeys://?ssl_cert_reqs=required")
        assert pool.get_connection("_").cert_reqs == ssl.CERT_REQUIRED

        pool = DummyConnectionPool.from_url("valkeys://?ssl_check_hostname=False")
        assert pool.get_connection("_").check_hostname is False

        pool = DummyConnectionPool.from_url("valkeys://?ssl_check_hostname=True")
        assert pool.get_connection("_").check_hostname is True


class TestConnection:
    def test_on_connect_error(self):
        """
        An error in Connection.on_connect should disconnect from the server
        see for details: https://github.com/andymccurdy/redis-py/issues/368
        """
        # this assumes the Valkey server being tested against doesn't have
        # 9999 databases ;)
        bad_connection = valkey.Valkey(db=9999)
        # an error should be raised on connect
        with pytest.raises(valkey.ValkeyError):
            bad_connection.info()
        pool = bad_connection.connection_pool
        assert len(pool._available_connections) == 1
        assert not pool._available_connections[0]._sock

    @pytest.mark.onlynoncluster
    @skip_if_server_version_lt("2.8.8")
    def test_busy_loading_disconnects_socket(self, r):
        """
        If Valkey raises a LOADING error, the connection should be
        disconnected and a BusyLoadingError raised
        """
        with pytest.raises(valkey.BusyLoadingError):
            r.execute_command("DEBUG", "ERROR", "LOADING fake message")
        assert not r.connection._sock

    @pytest.mark.onlynoncluster
    @skip_if_server_version_lt("2.8.8")
    def test_busy_loading_from_pipeline_immediate_command(self, r):
        """
        BusyLoadingErrors should raise from Pipelines that execute a
        command immediately, like WATCH does.
        """
        pipe = r.pipeline()
        with pytest.raises(valkey.BusyLoadingError):
            pipe.immediate_execute_command("DEBUG", "ERROR", "LOADING fake message")
        pool = r.connection_pool
        assert not pipe.connection
        assert len(pool._available_connections) == 1
        assert not pool._available_connections[0]._sock

    @pytest.mark.onlynoncluster
    @skip_if_server_version_lt("2.8.8")
    def test_busy_loading_from_pipeline(self, r):
        """
        BusyLoadingErrors should be raised from a pipeline execution
        regardless of the raise_on_error flag.
        """
        pipe = r.pipeline()
        pipe.execute_command("DEBUG", "ERROR", "LOADING fake message")
        with pytest.raises(valkey.BusyLoadingError):
            pipe.execute()
        pool = r.connection_pool
        assert not pipe.connection
        assert len(pool._available_connections) == 1
        assert not pool._available_connections[0]._sock

    @skip_if_server_version_lt("2.8.8")
    def test_read_only_error(self, r):
        "READONLY errors get turned into ReadOnlyError exceptions"
        with pytest.raises(valkey.ReadOnlyError):
            r.execute_command("DEBUG", "ERROR", "READONLY blah blah")

    def test_oom_error(self, r):
        "OOM errors get turned into OutOfMemoryError exceptions"
        with pytest.raises(valkey.OutOfMemoryError):
            # note: don't use the DEBUG OOM command since it's not the same
            # as the db being full
            r.execute_command("DEBUG", "ERROR", "OOM blah blah")

    def test_connect_from_url_tcp(self):
        connection = valkey.Valkey.from_url("valkey://localhost")
        pool = connection.connection_pool

        assert re.match(
            r"< .*?([^\.]+) \( < .*?([^\.]+) \( (.+) \) > \) >", repr(pool), re.VERBOSE
        ).groups() == (
            "ConnectionPool",
            "Connection",
            "host=localhost,port=6379,db=0",
        )

    def test_connect_from_url_unix(self):
        connection = valkey.Valkey.from_url("unix:///path/to/socket")
        pool = connection.connection_pool

        assert re.match(
            r"< .*?([^\.]+) \( < .*?([^\.]+) \( (.+) \) > \) >", repr(pool), re.VERBOSE
        ).groups() == (
            "ConnectionPool",
            "UnixDomainSocketConnection",
            "path=/path/to/socket,db=0",
        )

    def test_connect_no_auth_configured(self, r):
        """
        AuthenticationError should be raised when the server is not configured with auth
        but credentials are supplied by the user.
        """
        # Server < 6
        with pytest.raises(valkey.AuthenticationError):
            r.execute_command(
                "DEBUG", "ERROR", "ERR Client sent AUTH, but no password is set"
            )

        # Server >= 6
        with pytest.raises(valkey.AuthenticationError):
            r.execute_command(
                "DEBUG",
                "ERROR",
                "ERR AUTH <password> called without any password "
                "configured for the default user. Are you sure "
                "your configuration is correct?",
            )

    def test_connect_invalid_auth_credentials_supplied(self, r):
        """
        AuthenticationError should be raised when sending invalid username/password
        """
        with pytest.raises(valkey.AuthenticationError):
            r.execute_command("DEBUG", "ERROR", "WRONGPASS")


@pytest.mark.onlynoncluster
class TestMultiConnectionClient:
    @pytest.fixture()
    def r(self, request):
        return _get_client(valkey.Valkey, request, single_connection_client=False)

    def test_multi_connection_command(self, r):
        assert not r.connection
        assert r.set("a", "123")
        assert r.get("a") == b"123"


@pytest.mark.onlynoncluster
class TestHealthCheck:
    interval = 60

    @pytest.fixture()
    def r(self, request):
        return _get_client(valkey.Valkey, request, health_check_interval=self.interval)

    def assert_interval_advanced(self, connection):
        diff = connection.next_health_check - time.time()
        assert self.interval > diff > (self.interval - 1)

    def test_health_check_runs(self, r):
        r.connection.next_health_check = time.time() - 1
        r.connection.check_health()
        self.assert_interval_advanced(r.connection)

    def test_arbitrary_command_invokes_health_check(self, r):
        # invoke a command to make sure the connection is entirely setup
        r.get("foo")
        r.connection.next_health_check = time.time()
        with mock.patch.object(
            r.connection, "send_command", wraps=r.connection.send_command
        ) as m:
            r.get("foo")
            m.assert_called_with("PING", check_health=False)

        self.assert_interval_advanced(r.connection)

    def test_arbitrary_command_advances_next_health_check(self, r):
        r.get("foo")
        next_health_check = r.connection.next_health_check
        r.get("foo")
        assert next_health_check < r.connection.next_health_check

    def test_health_check_not_invoked_within_interval(self, r):
        r.get("foo")
        with mock.patch.object(
            r.connection, "send_command", wraps=r.connection.send_command
        ) as m:
            r.get("foo")
            ping_call_spec = (("PING",), {"check_health": False})
            assert ping_call_spec not in m.call_args_list

    def test_health_check_in_pipeline(self, r):
        with r.pipeline(transaction=False) as pipe:
            pipe.connection = pipe.connection_pool.get_connection("_")
            pipe.connection.next_health_check = 0
            with mock.patch.object(
                pipe.connection, "send_command", wraps=pipe.connection.send_command
            ) as m:
                responses = pipe.set("foo", "bar").get("foo").execute()
                m.assert_any_call("PING", check_health=False)
                assert responses == [True, b"bar"]

    def test_health_check_in_transaction(self, r):
        with r.pipeline(transaction=True) as pipe:
            pipe.connection = pipe.connection_pool.get_connection("_")
            pipe.connection.next_health_check = 0
            with mock.patch.object(
                pipe.connection, "send_command", wraps=pipe.connection.send_command
            ) as m:
                responses = pipe.set("foo", "bar").get("foo").execute()
                m.assert_any_call("PING", check_health=False)
                assert responses == [True, b"bar"]

    def test_health_check_in_watched_pipeline(self, r):
        r.set("foo", "bar")
        with r.pipeline(transaction=False) as pipe:
            pipe.connection = pipe.connection_pool.get_connection("_")
            pipe.connection.next_health_check = 0
            with mock.patch.object(
                pipe.connection, "send_command", wraps=pipe.connection.send_command
            ) as m:
                pipe.watch("foo")
                # the health check should be called when watching
                m.assert_called_with("PING", check_health=False)
                self.assert_interval_advanced(pipe.connection)
                assert pipe.get("foo") == b"bar"

                # reset the mock to clear the call list and schedule another
                # health check
                m.reset_mock()
                pipe.connection.next_health_check = 0

                pipe.multi()
                responses = pipe.set("foo", "not-bar").get("foo").execute()
                assert responses == [True, b"not-bar"]
                m.assert_any_call("PING", check_health=False)

    def test_health_check_in_pubsub_before_subscribe(self, r):
        "A health check happens before the first [p]subscribe"
        p = r.pubsub()
        p.connection = p.connection_pool.get_connection("_")
        p.connection.next_health_check = 0
        with mock.patch.object(
            p.connection, "send_command", wraps=p.connection.send_command
        ) as m:
            assert not p.subscribed
            p.subscribe("foo")
            # the connection is not yet in pubsub mode, so the normal
            # ping/pong within connection.send_command should check
            # the health of the connection
            m.assert_any_call("PING", check_health=False)
            self.assert_interval_advanced(p.connection)

            subscribe_message = wait_for_message(p)
            assert subscribe_message["type"] == "subscribe"

    def test_health_check_in_pubsub_after_subscribed(self, r):
        """
        Pubsub can handle a new subscribe when it's time to check the
        connection health
        """
        p = r.pubsub()
        p.connection = p.connection_pool.get_connection("_")
        p.connection.next_health_check = 0
        with mock.patch.object(
            p.connection, "send_command", wraps=p.connection.send_command
        ) as m:
            p.subscribe("foo")
            subscribe_message = wait_for_message(p)
            assert subscribe_message["type"] == "subscribe"
            self.assert_interval_advanced(p.connection)
            # because we weren't subscribed when sending the subscribe
            # message to 'foo', the connection's standard check_health ran
            # prior to subscribing.
            m.assert_any_call("PING", check_health=False)

            p.connection.next_health_check = 0
            m.reset_mock()

            p.subscribe("bar")
            # the second subscribe issues exactly only command (the subscribe)
            # and the health check is not invoked
            m.assert_called_once_with("SUBSCRIBE", "bar", check_health=False)

            # since no message has been read since the health check was
            # reset, it should still be 0
            assert p.connection.next_health_check == 0

            subscribe_message = wait_for_message(p)
            assert subscribe_message["type"] == "subscribe"
            assert wait_for_message(p) is None
            # now that the connection is subscribed, the pubsub health
            # check should have taken over and include the HEALTH_CHECK_MESSAGE
            m.assert_any_call("PING", p.HEALTH_CHECK_MESSAGE, check_health=False)
            self.assert_interval_advanced(p.connection)

    def test_health_check_in_pubsub_poll(self, r):
        """
        Polling a pubsub connection that's subscribed will regularly
        check the connection's health.
        """
        p = r.pubsub()
        p.connection = p.connection_pool.get_connection("_")
        with mock.patch.object(
            p.connection, "send_command", wraps=p.connection.send_command
        ) as m:
            p.subscribe("foo")
            subscribe_message = wait_for_message(p)
            assert subscribe_message["type"] == "subscribe"
            self.assert_interval_advanced(p.connection)

            # polling the connection before the health check interval
            # doesn't result in another health check
            m.reset_mock()
            next_health_check = p.connection.next_health_check
            assert wait_for_message(p) is None
            assert p.connection.next_health_check == next_health_check
            m.assert_not_called()

            # reset the health check and poll again
            # we should not receive a pong message, but the next_health_check
            # should be advanced
            p.connection.next_health_check = 0
            assert wait_for_message(p) is None
            m.assert_called_with("PING", p.HEALTH_CHECK_MESSAGE, check_health=False)
            self.assert_interval_advanced(p.connection)


@pytest.mark.parametrize("url", ["valkey://h:6379/abc", "valkey://h:6379/0/extra"])
def test_from_url_invalid_db_path_raises(url):
    # a non-integer path was silently ignored and the client silently
    # connected to db 0
    with pytest.raises(ValueError, match="invalid database"):
        valkey.Valkey.from_url(url)


def test_from_url_negative_db_raises():
    with pytest.raises(ValueError, match="non-negative"):
        valkey.Valkey.from_url("valkey://h:6379/-1")


@pytest.mark.parametrize("url", ["valkey://h:6379", "valkey://h:6379/"])
def test_from_url_without_db_still_defaults_to_zero(url):
    client = valkey.Valkey.from_url(url)
    assert client.connection_pool.connection_kwargs.get("db", 0) == 0


def test_from_url_valid_db():
    client = valkey.Valkey.from_url("valkey://h:6379/5")
    assert client.connection_pool.connection_kwargs["db"] == 5
