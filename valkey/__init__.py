from valkey import asyncio  # noqa
from valkey.backoff import default_backoff
from valkey.client import StrictValkey, Valkey
from valkey.cluster import ValkeyCluster
from valkey.connection import (
    BlockingConnectionPool,
    Connection,
    ConnectionPool,
    SSLConnection,
    UnixDomainSocketConnection,
)
from valkey.credentials import CredentialProvider, UsernamePasswordCredentialProvider
from valkey.exceptions import (
    AuthenticationError,
    AuthenticationWrongNumberOfArgsError,
    BusyLoadingError,
    ChildDeadlockedError,
    ConnectionClosedError,
    ConnectionError,
    DataError,
    InvalidResponse,
    OutOfMemoryError,
    PubSubError,
    ReadOnlyError,
    RedirectError,
    ResponseError,
    TimeoutError,
    ValkeyError,
    WatchError,
)
from valkey.sentinel import (
    Sentinel,
    SentinelConnectionPool,
    SentinelManagedConnection,
    SentinelManagedSSLConnection,
)


def int_or_str(value):
    try:
        return int(value)
    except ValueError:
        return value


__version__ = "6.2.0rc2"
VERSION = tuple(map(int_or_str, __version__.split(".")))

Redis = Valkey
StrictRedis = StrictValkey
RedisCluster = ValkeyCluster
RedisError = ValkeyError

from_url = Valkey.from_url


__all__ = [
    "AuthenticationError",
    "AuthenticationWrongNumberOfArgsError",
    "BlockingConnectionPool",
    "BusyLoadingError",
    "ChildDeadlockedError",
    "Connection",
    "ConnectionClosedError",
    "ConnectionError",
    "ConnectionPool",
    "CredentialProvider",
    "DataError",
    "InvalidResponse",
    "OutOfMemoryError",
    "PubSubError",
    "RedirectError",
    "ReadOnlyError",
    "Redis",
    "RedisCluster",
    "RedisError",
    "ResponseError",
    "SSLConnection",
    "Sentinel",
    "SentinelConnectionPool",
    "SentinelManagedConnection",
    "SentinelManagedSSLConnection",
    "StrictRedis",
    "StrictValkey",
    "TimeoutError",
    "UnixDomainSocketConnection",
    "UsernamePasswordCredentialProvider",
    "Valkey",
    "ValkeyCluster",
    "ValkeyError",
    "WatchError",
    "default_backoff",
    "from_url",
]
