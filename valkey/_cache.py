import copy
import os
import random
import threading
import time
import weakref
from abc import ABC, abstractmethod
from collections import OrderedDict, defaultdict
from enum import Enum
from typing import Any, List, Sequence, Union

from valkey.typing import KeyT, ResponseT


class EvictionPolicy(str, Enum):
    LRU = "lru"
    LFU = "lfu"
    RANDOM = "random"


DEFAULT_EVICTION_POLICY = EvictionPolicy.LRU

DEFAULT_DENY_LIST = [
    "BF.CARD",
    "BF.DEBUG",
    "BF.EXISTS",
    "BF.INFO",
    "BF.MEXISTS",
    "BF.SCANDUMP",
    "CF.COMPACT",
    "CF.COUNT",
    "CF.DEBUG",
    "CF.EXISTS",
    "CF.INFO",
    "CF.MEXISTS",
    "CF.SCANDUMP",
    "CMS.INFO",
    "CMS.QUERY",
    "DUMP",
    "EXPIRETIME",
    "FT.AGGREGATE",
    "FT.ALIASADD",
    "FT.ALIASDEL",
    "FT.ALIASUPDATE",
    "FT.CURSOR",
    "FT.EXPLAIN",
    "FT.EXPLAINCLI",
    "FT.GET",
    "FT.INFO",
    "FT.MGET",
    "FT.PROFILE",
    "FT.SEARCH",
    "FT.SPELLCHECK",
    "FT.SUGGET",
    "FT.SUGLEN",
    "FT.SYNDUMP",
    "FT.TAGVALS",
    "FT._ALIASADDIFNX",
    "FT._ALIASDELIFX",
    "HRANDFIELD",
    "JSON.DEBUG",
    "PEXPIRETIME",
    "PFCOUNT",
    "PTTL",
    "SRANDMEMBER",
    "TDIGEST.BYRANK",
    "TDIGEST.BYREVRANK",
    "TDIGEST.CDF",
    "TDIGEST.INFO",
    "TDIGEST.MAX",
    "TDIGEST.MIN",
    "TDIGEST.QUANTILE",
    "TDIGEST.RANK",
    "TDIGEST.REVRANK",
    "TDIGEST.TRIMMED_MEAN",
    "TOPK.INFO",
    "TOPK.LIST",
    "TOPK.QUERY",
    "TOUCH",
    "TTL",
]

DEFAULT_ALLOW_LIST = [
    "BITCOUNT",
    "BITFIELD_RO",
    "BITPOS",
    "EXISTS",
    "GEODIST",
    "GEOHASH",
    "GEOPOS",
    "GEORADIUSBYMEMBER_RO",
    "GEORADIUS_RO",
    "GEOSEARCH",
    "GET",
    "GETBIT",
    "GETRANGE",
    "HEXISTS",
    "HGET",
    "HGETALL",
    "HKEYS",
    "HLEN",
    "HMGET",
    "HSTRLEN",
    "HVALS",
    "JSON.ARRINDEX",
    "JSON.ARRLEN",
    "JSON.GET",
    "JSON.MGET",
    "JSON.OBJKEYS",
    "JSON.OBJLEN",
    "JSON.RESP",
    "JSON.STRLEN",
    "JSON.TYPE",
    "LCS",
    "LINDEX",
    "LLEN",
    "LPOS",
    "LRANGE",
    "MGET",
    "SCARD",
    "SDIFF",
    "SINTER",
    "SINTERCARD",
    "SISMEMBER",
    "SMEMBERS",
    "SMISMEMBER",
    "SORT_RO",
    "STRLEN",
    "SUBSTR",
    "SUNION",
    "TS.GET",
    "TS.INFO",
    "TS.RANGE",
    "TS.REVRANGE",
    "TYPE",
    "XLEN",
    "XPENDING",
    "XRANGE",
    "XREAD",
    "XREVRANGE",
    "ZCARD",
    "ZCOUNT",
    "ZDIFF",
    "ZINTER",
    "ZINTERCARD",
    "ZLEXCOUNT",
    "ZMSCORE",
    "ZRANGE",
    "ZRANGEBYLEX",
    "ZRANGEBYSCORE",
    "ZRANK",
    "ZREVRANGE",
    "ZREVRANGEBYLEX",
    "ZREVRANGEBYSCORE",
    "ZREVRANK",
    "ZSCORE",
    "ZUNION",
]

_RESPONSE = "response"
_KEYS = "keys"
_CTIME = "ctime"
_ACCESS_COUNT = "access_count"


class AbstractCache(ABC):
    """
    An abstract base class for client caching implementations.
    If you want to implement your own cache you must support these methods.
    """

    @abstractmethod
    def set(
        self,
        command: Union[str, Sequence[str]],
        response: ResponseT,
        keys_in_command: List[KeyT],
    ):
        pass

    @abstractmethod
    def get(self, command: Union[str, Sequence[str]]) -> ResponseT:
        pass

    @abstractmethod
    def delete_command(self, command: Union[str, Sequence[str]]):
        pass

    @abstractmethod
    def delete_commands(self, commands: List[Union[str, Sequence[str]]]):
        pass

    @abstractmethod
    def flush(self):
        pass

    @abstractmethod
    def invalidate_key(self, key: KeyT):
        pass


# All instances of _LocalCache, to reset them in a forked child
_local_caches: "weakref.WeakSet[_LocalCache]" = weakref.WeakSet()


def _reset_local_caches() -> None:
    for cache in _local_caches:
        cache._reset()


# Not available on Windows, which has no fork()
if hasattr(os, "register_at_fork"):
    os.register_at_fork(after_in_child=_reset_local_caches)


class _LocalCache(AbstractCache):
    """
    A caching mechanism for storing valkey commands and their responses.

    An instance can be shared between threads. After a fork, the child starts
    with an empty cache.

    Args:
        max_size (int): The maximum number of commands to be stored in the cache.
        ttl (int): The time-to-live for each command in seconds.
        eviction_policy (EvictionPolicy): The eviction policy to use for removing
            commands when the cache is full.

    Attributes:
        max_size (int): The maximum number of commands to be stored in the cache.
        ttl (int): The time-to-live for each command in seconds.
        eviction_policy (EvictionPolicy): The eviction policy used for cache management.
        cache (OrderedDict): The ordered dictionary to store commands and their
            metadata.
        key_commands_map (defaultdict): A mapping of keys to the set of commands
            that use each key.
        commands_ttl_list (list): A list to keep track of the commands in the
            order they were added.
    """

    def __init__(
        self,
        max_size: int = 10000,
        ttl: int = 0,
        eviction_policy: EvictionPolicy = DEFAULT_EVICTION_POLICY,
    ):
        self.max_size = max_size
        self.ttl = ttl
        self.eviction_policy = eviction_policy
        self._reset()
        _local_caches.add(self)

    def _reset(self) -> None:
        # Also called in a forked child: the inherited lock may be held by a thread
        # that does not exist there, and the entries may be half-updated.
        #
        # Reentrant because some operations use delete_command().
        self._lock = threading.RLock()
        self._flush_pending = False
        self.cache: OrderedDict[str | Sequence[str], dict[str, Any]] = OrderedDict()
        self.key_commands_map: defaultdict[KeyT, set] = defaultdict(set)
        self.commands_ttl_list: list[str | Sequence[str]] = []

    def _flush_if_pending(self) -> None:
        """Finish a flush() that could not get the lock. Call it after locking."""
        if self._flush_pending:
            self._flush_pending = False
            self.cache.clear()
            self.key_commands_map.clear()
            self.commands_ttl_list = []

    def set(
        self,
        command: Union[str, Sequence[str]],
        response: ResponseT,
        keys_in_command: List[KeyT],
    ):
        """
        Set a valkey command and its response in the cache.

        Args:
            command (Union[str, Sequence[str]]): The valkey command.
            response (ResponseT): The response associated with the command.
            keys_in_command (List[KeyT]): The list of keys used in the command.
        """
        with self._lock:
            self._flush_if_pending()
            if len(self.cache) >= self.max_size:
                self._evict()
            self.cache[command] = {
                _RESPONSE: response,
                _KEYS: keys_in_command,
                _CTIME: time.monotonic(),
                _ACCESS_COUNT: 0,  # Used only for LFU
            }
            self._update_key_commands_map(keys_in_command, command)
            self.commands_ttl_list.append(command)

    def get(self, command: Union[str, Sequence[str]]) -> ResponseT | None:
        """
        Get the response for a valkey command from the cache.

        Args:
            command (Union[str, Sequence[str]]): The valkey command.

        Returns:
            ResponseT: The response associated with the command, or None if the
                command is not in the cache.
        """
        with self._lock:
            self._flush_if_pending()
            if command not in self.cache:
                return None

            if self._is_expired(command):
                self.delete_command(command)
                return None
            self._update_access(command)
            response = self.cache[command]["response"]
        return copy.deepcopy(response)

    def delete_command(self, command: Union[str, Sequence[str]]):
        """
        Delete a valkey command and its metadata from the cache.

        Args:
            command (Union[str, Sequence[str]]): The valkey command to be deleted.
        """
        with self._lock:
            self._flush_if_pending()
            if command in self.cache:
                keys_in_command = self.cache[command].get("keys")
                self._del_key_commands_map(
                    keys_in_command,  # type: ignore[arg-type]
                    command,
                )
                self.commands_ttl_list.remove(command)
                del self.cache[command]

    def delete_commands(self, commands: List[Union[str, Sequence[str]]]):
        """
        Delete multiple commands and their metadata from the cache.

        Args:
            commands (List[Union[str, Sequence[str]]]): The list of commands to be
            deleted.
        """
        with self._lock:
            self._flush_if_pending()
            for command in commands:
                self.delete_command(command)

    def flush(self):
        """Clear the entire cache, removing all valkey commands and metadata."""
        # Don't wait for the lock. Connection.disconnect() calls this, and the pool
        # may hold its own lock then. The thread that holds the cache lock may be
        # waiting for that one: garbage collection can run PubSub.__del__, which
        # releases a connection, at any time.
        self._flush_pending = True
        # Garbage collection can also run this in the middle of an operation of the
        # same thread. Let the next operation flush, or this one could fail.
        if self._lock._is_owned():  # type: ignore[attr-defined]
            return
        if self._lock.acquire(blocking=False):
            try:
                self._flush_if_pending()
            finally:
                self._lock.release()

    def _is_expired(self, command: Union[str, Sequence[str]]) -> bool:
        """
        Check if a valkey command has expired based on its time-to-live.

        Args:
            command (Union[str, Sequence[str]]): The valkey command.

        Returns:
            bool: True if the command has expired, False otherwise.
        """
        if self.ttl == 0:
            return False
        return time.monotonic() - self.cache[command]["ctime"] > self.ttl

    def _update_access(self, command: Union[str, Sequence[str]]):
        """
        Update the access information for a valkey command based on the eviction policy.

        Args:
            command (Union[str, Sequence[str]]): The valkey command.
        """
        if self.eviction_policy == EvictionPolicy.LRU:
            self.cache.move_to_end(command)
        elif self.eviction_policy == EvictionPolicy.LFU:
            self.cache[command]["access_count"] = (
                self.cache.get(command, {}).get("access_count", 0) + 1
            )
            self.cache.move_to_end(command)
        elif self.eviction_policy == EvictionPolicy.RANDOM:
            pass  # Random eviction doesn't require updates

    def _evict(self):
        """Evict a valkey command from the cache based on the eviction policy."""
        if self._is_expired(self.commands_ttl_list[0]):
            self.delete_command(self.commands_ttl_list[0])
        elif self.eviction_policy == EvictionPolicy.LRU:
            self.cache.popitem(last=False)
        elif self.eviction_policy == EvictionPolicy.LFU:
            min_access_command = min(
                self.cache, key=lambda k: self.cache[k].get("access_count", 0)
            )
            self.cache.pop(min_access_command)
        elif self.eviction_policy == EvictionPolicy.RANDOM:
            random_command = random.choice(list(self.cache.keys()))
            self.cache.pop(random_command)

    def _update_key_commands_map(
        self, keys: List[KeyT], command: Union[str, Sequence[str]]
    ):
        """
        Update the key_commands_map with command that uses the keys.

        Args:
            keys (List[KeyT]): The list of keys used in the command.
            command (Union[str, Sequence[str]]): The valkey command.
        """
        for key in keys:
            self.key_commands_map[key].add(command)

    def _del_key_commands_map(
        self, keys: List[KeyT], command: Union[str, Sequence[str]]
    ):
        """
        Remove a valkey command from the key_commands_map.

        Args:
            keys (List[KeyT]): The list of keys used in the valkey command.
            command (Union[str, Sequence[str]]): The valkey command.
        """
        for key in keys:
            self.key_commands_map[key].remove(command)

    def invalidate_key(self, key: KeyT):
        """
        Invalidate (delete) all valkey commands associated with a specific key.

        Args:
            key (KeyT): The key to be invalidated.
        """
        with self._lock:
            self._flush_if_pending()
            if key not in self.key_commands_map:
                return
            commands = list(self.key_commands_map[key])
            for command in commands:
                self.delete_command(command)
