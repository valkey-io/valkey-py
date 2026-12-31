# from __future__ import annotations

import datetime
import hashlib
import warnings
from typing import (
    TYPE_CHECKING,
    Any,
    AsyncIterator,
    Awaitable,
    Callable,
    Generic,
    Iterable,
    Iterator,
    List,
    Literal,
    Mapping,
    NoReturn,
    Sequence,
    TypeVar,
    Union,
    overload,
)

from valkey.exceptions import ConnectionError, DataError, NoScriptError, ValkeyError
from valkey.typing import (
    AbsExpiryT,
    ACLGetUserData,
    ACLLogData,
    AnyEncodableT,
    AnyFieldT,
    AnyKeyT,
    AsyncClientProtocol,
    BitfieldOffsetT,
    BlockingPopResult,
    BZPopResultT,
    ChannelT,
    CommandsProtocol,
    ConsumerT,
    EncodableT,
    ExpiryT,
    FieldT,
    FunctionListEntryT,
    FunctionStatsT,
    GeoSearchReplyT,
    GroupT,
    InfoData,
    KeysT,
    KeyT,
    LCSIdxData,
    MemoryStatsData,
    PatternT,
    ResponseT,
    ScriptTextT,
    StreamEntryT,
    StreamIdT,
    StreamReadResp2T,
    StreamReadResp3T,
    StringTypeT,
    SyncClientProtocol,
    TimeoutSecT,
    XPendingRangeEntry,
    XPendingResult,
    ZMPopResultT,
    ZPopResultT,
    ZScoreBoundT,
    ZSetScorePairsT,
    ZSetWithScoresRawT,
)

from .helpers import list_or_args

if TYPE_CHECKING:
    from valkey.asyncio.client import Valkey as AsyncValkey
    from valkey.client import Valkey

_ScoreCastReturnT = TypeVar("_ScoreCastReturnT")


class ACLCommands(CommandsProtocol):
    """
    Valkey Access Control List (ACL) commands.
    see: https://valkey.io/topics/acl
    """

    @overload
    def acl_cat(
        self: SyncClientProtocol, category: str | None = None, **kwargs
    ) -> list[StringTypeT]: ...

    @overload
    def acl_cat(
        self: AsyncClientProtocol, category: str | None = None, **kwargs
    ) -> Awaitable[list[StringTypeT]]: ...

    def acl_cat(
        self, category: str | None = None, **kwargs
    ) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """
        Returns a list of categories or commands within a category.

        If ``category`` is not supplied, returns a list of all categories.
        If ``category`` is supplied, returns a list of all commands within
        that category.

        For more information see https://valkey.io/commands/acl-cat
        """
        pieces: list[EncodableT] = [category] if category else []
        return self.execute_command("ACL CAT", *pieces, **kwargs)

    @overload
    def acl_deluser(self: SyncClientProtocol, *username: str, **kwargs) -> int: ...

    @overload
    def acl_deluser(
        self: AsyncClientProtocol, *username: str, **kwargs
    ) -> Awaitable[int]: ...

    def acl_deluser(self, *username: str, **kwargs) -> int | Awaitable[int]:
        """
        Delete the ACL for the specified ``username``\\s

        For more information see https://valkey.io/commands/acl-deluser
        """
        return self.execute_command("ACL DELUSER", *username, **kwargs)

    @overload
    def acl_dryrun(
        self: SyncClientProtocol, username, *args, **kwargs
    ) -> StringTypeT: ...

    @overload
    def acl_dryrun(
        self: AsyncClientProtocol, username, *args, **kwargs
    ) -> Awaitable[StringTypeT]: ...

    def acl_dryrun(
        self, username, *args, **kwargs
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Simulate the execution of a given command by a given ``username``.

        For more information see https://valkey.io/commands/acl-dryrun
        """
        return self.execute_command("ACL DRYRUN", username, *args, **kwargs)

    @overload
    def acl_genpass(
        self: SyncClientProtocol, bits: int | None = None, **kwargs
    ) -> StringTypeT: ...

    @overload
    def acl_genpass(
        self: AsyncClientProtocol, bits: int | None = None, **kwargs
    ) -> Awaitable[StringTypeT]: ...

    def acl_genpass(
        self, bits: int | None = None, **kwargs
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """Generate a random password value.
        If ``bits`` is supplied then use this number of bits, rounded to
        the next multiple of 4.
        See: https://valkey.io/commands/acl-genpass
        """
        pieces = []
        if bits is not None:
            try:
                b = int(bits)
                if b < 0 or b > 4096:
                    raise ValueError
                pieces.append(b)
            except ValueError:
                raise DataError(
                    "genpass optionally accepts a bits argument, between 0 and 4096."
                )
        return self.execute_command("ACL GENPASS", *pieces, **kwargs)

    @overload
    def acl_getuser(
        self: SyncClientProtocol, username: str, **kwargs
    ) -> ACLGetUserData: ...

    @overload
    def acl_getuser(
        self: AsyncClientProtocol, username: str, **kwargs
    ) -> Awaitable[ACLGetUserData]: ...

    def acl_getuser(
        self, username: str, **kwargs
    ) -> ACLGetUserData | Awaitable[ACLGetUserData]:
        """
        Get the ACL details for the specified ``username``.

        If ``username`` does not exist, return None

        For more information see https://valkey.io/commands/acl-getuser
        """
        return self.execute_command("ACL GETUSER", username, **kwargs)

    @overload
    def acl_help(self: SyncClientProtocol, **kwargs) -> list[StringTypeT]: ...

    @overload
    def acl_help(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[list[StringTypeT]]: ...

    def acl_help(self, **kwargs) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """The ACL HELP command returns helpful text describing
        the different subcommands.

        For more information see https://valkey.io/commands/acl-help
        """
        return self.execute_command("ACL HELP", **kwargs)

    @overload
    def acl_list(self: SyncClientProtocol, **kwargs) -> list[StringTypeT]: ...

    @overload
    def acl_list(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[list[StringTypeT]]: ...

    def acl_list(self, **kwargs) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """
        Return a list of all ACLs on the server

        For more information see https://valkey.io/commands/acl-list
        """
        return self.execute_command("ACL LIST", **kwargs)

    @overload
    def acl_log(
        self: SyncClientProtocol, count: int | None = None, **kwargs
    ) -> ACLLogData: ...

    @overload
    def acl_log(
        self: AsyncClientProtocol, count: int | None = None, **kwargs
    ) -> Awaitable[ACLLogData]: ...

    def acl_log(
        self, count: Union[int, None] = None, **kwargs
    ) -> ACLLogData | Awaitable[ACLLogData]:
        """
        Get ACL logs as a list.
        :param int count: Get logs[0:count].
        :rtype: List.

        For more information see https://valkey.io/commands/acl-log
        """
        args = []
        if count is not None:
            if not isinstance(count, int):
                raise DataError("ACL LOG count must be an integer")
            args.append(count)

        return self.execute_command("ACL LOG", *args, **kwargs)

    @overload
    def acl_log_reset(self: SyncClientProtocol, **kwargs) -> Literal[True]: ...

    @overload
    def acl_log_reset(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[Literal[True]]: ...

    def acl_log_reset(self, **kwargs) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Reset ACL logs.
        :rtype: Boolean.

        For more information see https://valkey.io/commands/acl-log
        """
        args = [b"RESET"]
        return self.execute_command("ACL LOG", *args, **kwargs)

    @overload
    def acl_load(self: SyncClientProtocol, **kwargs) -> Literal[True]: ...

    @overload
    def acl_load(self: AsyncClientProtocol, **kwargs) -> Awaitable[Literal[True]]: ...

    def acl_load(self, **kwargs) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Load ACL rules from the configured ``aclfile``.

        Note that the server must be configured with the ``aclfile``
        directive to be able to load ACL rules from an aclfile.

        For more information see https://valkey.io/commands/acl-load
        """
        return self.execute_command("ACL LOAD", **kwargs)

    @overload
    def acl_save(self: SyncClientProtocol, **kwargs) -> Literal[True]: ...

    @overload
    def acl_save(self: AsyncClientProtocol, **kwargs) -> Awaitable[Literal[True]]: ...

    def acl_save(self, **kwargs) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Save ACL rules to the configured ``aclfile``.

        Note that the server must be configured with the ``aclfile``
        directive to be able to save ACL rules to an aclfile.

        For more information see https://valkey.io/commands/acl-save
        """
        return self.execute_command("ACL SAVE", **kwargs)

    @overload
    def acl_setuser(
        self: SyncClientProtocol,
        username: str,
        enabled: bool = False,
        nopass: bool = False,
        passwords: str | Iterable[str] | None = None,
        hashed_passwords: str | Iterable[str] | None = None,
        categories: Iterable[str] | None = None,
        commands: Iterable[str] | None = None,
        keys: Iterable[KeyT] | None = None,
        channels: Iterable[ChannelT] | None = None,
        selectors: Iterable[tuple[str, KeyT]] | None = None,
        reset: bool = False,
        reset_keys: bool = False,
        reset_channels: bool = False,
        reset_passwords: bool = False,
        **kwargs,
    ) -> Literal[True]: ...

    @overload
    def acl_setuser(
        self: AsyncClientProtocol,
        username: str,
        enabled: bool = False,
        nopass: bool = False,
        passwords: str | Iterable[str] | None = None,
        hashed_passwords: str | Iterable[str] | None = None,
        categories: Iterable[str] | None = None,
        commands: Iterable[str] | None = None,
        keys: Iterable[KeyT] | None = None,
        channels: Iterable[ChannelT] | None = None,
        selectors: Iterable[tuple[str, KeyT]] | None = None,
        reset: bool = False,
        reset_keys: bool = False,
        reset_channels: bool = False,
        reset_passwords: bool = False,
        **kwargs,
    ) -> Awaitable[Literal[True]]: ...

    def acl_setuser(
        self,
        username: str,
        enabled: bool = False,
        nopass: bool = False,
        passwords: str | Iterable[str] | None = None,
        hashed_passwords: str | Iterable[str] | None = None,
        categories: Iterable[str] | None = None,
        commands: Iterable[str] | None = None,
        keys: Iterable[KeyT] | None = None,
        channels: Iterable[ChannelT] | None = None,
        selectors: Iterable[tuple[str, KeyT]] | None = None,
        reset: bool = False,
        reset_keys: bool = False,
        reset_channels: bool = False,
        reset_passwords: bool = False,
        **kwargs,
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Create or update an ACL user.

        Create or update the ACL for `username`. If the user already exists,
        the existing ACL is completely overwritten and replaced with the
        specified values.

        For more information, see https://valkey.io/commands/acl-setuser

        Args:
            username: The name of the user whose ACL is to be created or updated.
            enabled: Indicates whether the user should be allowed to authenticate.
                     Defaults to `False`.
            nopass: Indicates whether the user can authenticate without a password.
                    This cannot be `True` if `passwords` are also specified.
            passwords: A list of plain text passwords to add to or remove from the user.
                       Each password must be prefixed with a '+' to add or a '-' to
                       remove. For convenience, a single prefixed string can be used
                       when adding or removing a single password.
            hashed_passwords: A list of SHA-256 hashed passwords to add to or remove
                              from the user. Each hashed password must be prefixed with
                              a '+' to add or a '-' to remove. For convenience, a single
                              prefixed string can be used when adding or removing a
                              single password.
            categories: A list of strings representing category permissions. Each string
                        must be prefixed with either a '+' to add the category
                        permission or a '-' to remove the category permission.
            commands: A list of strings representing command permissions. Each string
                      must be prefixed with either a '+' to add the command permission
                      or a '-' to remove the command permission.
            keys: A list of key patterns to grant the user access to. Key patterns allow
                  ``'*'`` to support wildcard matching. For example, ``'*'`` grants
                  access to all keys while ``'cache:*'`` grants access to all keys that
                  are prefixed with ``cache:``.
                  `keys` should not be prefixed with a ``'~'``.
            reset: Indicates whether the user should be fully reset prior to applying
                   the new ACL. Setting this to `True` will remove all existing
                   passwords, flags, and privileges from the user and then apply the
                   specified rules. If `False`, the user's existing passwords, flags,
                   and privileges will be kept and any new specified rules will be
                   applied on top.
            reset_keys: Indicates whether the user's key permissions should be reset
                        prior to applying any new key permissions specified in `keys`.
                        If `False`, the user's existing key permissions will be kept and
                        any new specified key permissions will be applied on top.
            reset_channels: Indicates whether the user's channel permissions should be
                            reset prior to applying any new channel permissions
                            specified in `channels`. If `False`, the user's existing
                            channel permissions will be kept and any new specified
                            channel permissions will be applied on top.
            reset_passwords: Indicates whether to remove all existing passwords and the
                             `nopass` flag from the user prior to applying any new
                             passwords specified in `passwords` or `hashed_passwords`.
                             If `False`, the user's existing passwords and `nopass`
                             status will be kept and any new specified passwords or
                             hashed passwords will be applied on top.
        """
        encoder = self.get_encoder()
        pieces: List[EncodableT] = [username]

        if reset:
            pieces.append(b"reset")

        if reset_keys:
            pieces.append(b"resetkeys")

        if reset_channels:
            pieces.append(b"resetchannels")

        if reset_passwords:
            pieces.append(b"resetpass")

        if enabled:
            pieces.append(b"on")
        else:
            pieces.append(b"off")

        if (passwords or hashed_passwords) and nopass:
            raise DataError(
                "Cannot set 'nopass' and supply 'passwords' or 'hashed_passwords'"
            )

        if passwords:
            # as most users will have only one password, allow remove_passwords
            # to be specified as a simple string or a list
            passwords = list_or_args(passwords, [])
            for i, password in enumerate(passwords):
                password = encoder.encode(password)
                if password.startswith(b"+"):
                    pieces.append(b">%s" % password[1:])
                elif password.startswith(b"-"):
                    pieces.append(b"<%s" % password[1:])
                else:
                    raise DataError(
                        f"Password {i} must be prefixed with a "
                        f'"+" to add or a "-" to remove'
                    )

        if hashed_passwords:
            # as most users will have only one password, allow remove_passwords
            # to be specified as a simple string or a list
            hashed_passwords = list_or_args(hashed_passwords, [])
            for i, hashed_password in enumerate(hashed_passwords):
                hashed_password = encoder.encode(hashed_password)
                if hashed_password.startswith(b"+"):
                    pieces.append(b"#%s" % hashed_password[1:])
                elif hashed_password.startswith(b"-"):
                    pieces.append(b"!%s" % hashed_password[1:])
                else:
                    raise DataError(
                        f"Hashed password {i} must be prefixed with a "
                        f'"+" to add or a "-" to remove'
                    )

        if nopass:
            pieces.append(b"nopass")

        if categories:
            for category in categories:
                category = encoder.encode(category)
                # categories can be prefixed with one of (+@, +, -@, -)
                if category.startswith(b"+@"):
                    pieces.append(category)
                elif category.startswith(b"+"):
                    pieces.append(b"+@%s" % category[1:])
                elif category.startswith(b"-@"):
                    pieces.append(category)
                elif category.startswith(b"-"):
                    pieces.append(b"-@%s" % category[1:])
                else:
                    raise DataError(
                        f'Category "{encoder.decode(category, force=True)}" '
                        'must be prefixed with "+" or "-"'
                    )
        if commands:
            for cmd in commands:
                cmd = encoder.encode(cmd)
                if not cmd.startswith(b"+") and not cmd.startswith(b"-"):
                    raise DataError(
                        f'Command "{encoder.decode(cmd, force=True)}" '
                        'must be prefixed with "+" or "-"'
                    )
                pieces.append(cmd)

        if keys:
            for key in keys:
                key = encoder.encode(key)
                if not key.startswith(b"%") and not key.startswith(b"~"):
                    key = b"~%s" % key
                pieces.append(key)

        if channels:
            for channel in channels:
                channel = encoder.encode(channel)
                pieces.append(b"&%s" % channel)

        if selectors:
            for cmd, key in selectors:
                cmd = encoder.encode(cmd)
                if not cmd.startswith(b"+") and not cmd.startswith(b"-"):
                    raise DataError(
                        f'Command "{encoder.decode(cmd, force=True)}" '
                        'must be prefixed with "+" or "-"'
                    )

                key = encoder.encode(key)
                if not key.startswith(b"%") and not key.startswith(b"~"):
                    key = b"~%s" % key

                pieces.append(b"(%s %s)" % (cmd, key))

        return self.execute_command("ACL SETUSER", *pieces, **kwargs)

    @overload
    def acl_users(self: SyncClientProtocol, **kwargs) -> list[StringTypeT]: ...

    @overload
    def acl_users(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[list[StringTypeT]]: ...

    def acl_users(self, **kwargs) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """Returns a list of all registered users on the server.

        For more information see https://valkey.io/commands/acl-users
        """
        return self.execute_command("ACL USERS", **kwargs)

    @overload
    def acl_whoami(self: SyncClientProtocol, **kwargs) -> StringTypeT: ...

    @overload
    def acl_whoami(self: AsyncClientProtocol, **kwargs) -> Awaitable[StringTypeT]: ...

    def acl_whoami(self, **kwargs) -> StringTypeT | Awaitable[StringTypeT]:
        """Get the username for the current connection

        For more information see https://valkey.io/commands/acl-whoami
        """
        return self.execute_command("ACL WHOAMI", **kwargs)


AsyncACLCommands = ACLCommands


class ManagementCommands(CommandsProtocol):
    """
    Valkey management commands
    """

    @overload
    def auth(
        self: SyncClientProtocol, password: str, username: str | None = None, **kwargs
    ) -> bool: ...

    @overload
    def auth(
        self: AsyncClientProtocol, password: str, username: str | None = None, **kwargs
    ) -> Awaitable[bool]: ...

    def auth(
        self, password: str, username: str | None = None, **kwargs
    ) -> bool | Awaitable[bool]:
        """
        Authenticates the user. If you do not pass username, Valkey will try to
        authenticate for the "default" user. If you do pass username, it will
        authenticate for the given user.
        For more information see https://valkey.io/commands/auth
        """
        pieces = []
        if username is not None:
            pieces.append(username)
        pieces.append(password)
        return self.execute_command("AUTH", *pieces, **kwargs)

    @overload
    def bgrewriteaof(self: SyncClientProtocol, **kwargs) -> Literal[True]: ...

    @overload
    def bgrewriteaof(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[Literal[True]]: ...

    def bgrewriteaof(self, **kwargs) -> Literal[True] | Awaitable[Literal[True]]:
        """Tell the Valkey server to rewrite the AOF file from data in memory.

        For more information see https://valkey.io/commands/bgrewriteaof
        """
        return self.execute_command("BGREWRITEAOF", **kwargs)

    @overload
    def bgsave(
        self: SyncClientProtocol, schedule: bool = True, **kwargs
    ) -> Literal[True]: ...

    @overload
    def bgsave(
        self: AsyncClientProtocol, schedule: bool = True, **kwargs
    ) -> Awaitable[Literal[True]]: ...

    def bgsave(
        self, schedule: bool = True, **kwargs
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Tell the Valkey server to save its data to disk.  Unlike save(),
        this method is asynchronous and returns immediately.

        For more information see https://valkey.io/commands/bgsave
        """
        pieces = []
        if schedule:
            pieces.append("SCHEDULE")
        return self.execute_command("BGSAVE", *pieces, **kwargs)

    # TODO: role() could use a parser to return a tuple
    # The actual return type is:
    #   list[StringTypeT, int, list[list[StringTypeT]]]  # master
    #   | list[StringTypeT, StringTypeT, int, StringTypeT, int]  # replica
    #   | list[StringTypeT, list[StringTypeT]]  # sentinel
    @overload
    def role(self: SyncClientProtocol) -> list[StringTypeT | int | list[Any]]: ...

    @overload
    def role(
        self: AsyncClientProtocol,
    ) -> Awaitable[list[StringTypeT | int | list[Any]]]: ...

    def role(
        self,
    ) -> (
        list[StringTypeT | int | list[Any]]
        | Awaitable[list[StringTypeT | int | list[Any]]]
    ):
        """
        Provide information on the role of a Valkey instance in
        the context of replication, by returning if the instance
        is currently a master, slave, or sentinel.

        For more information see https://valkey.io/commands/role
        """
        return self.execute_command("ROLE")

    @overload
    def client_kill(self: SyncClientProtocol, address: str, **kwargs) -> int | bool: ...

    @overload
    def client_kill(
        self: AsyncClientProtocol, address: str, **kwargs
    ) -> Awaitable[int | bool]: ...

    def client_kill(self, address: str, **kwargs) -> (int | bool) | Awaitable[
        int | bool
    ]:
        """Disconnects the client at ``address`` (ip:port)

        For more information see https://valkey.io/commands/client-kill
        """
        return self.execute_command("CLIENT KILL", address, **kwargs)

    @overload
    def client_kill_filter(
        self: SyncClientProtocol,
        _id: str | None = None,
        _type: str | None = None,
        addr: str | None = None,
        skipme: bool | None = None,
        laddr: str | None = None,
        user: str | None = None,
        maxage: int | None = None,
        **kwargs,
    ) -> int | bool: ...

    @overload
    def client_kill_filter(
        self: AsyncClientProtocol,
        _id: str | None = None,
        _type: str | None = None,
        addr: str | None = None,
        skipme: bool | None = None,
        laddr: str | None = None,
        user: str | None = None,
        maxage: int | None = None,
        **kwargs,
    ) -> Awaitable[int | bool]: ...

    def client_kill_filter(
        self,
        _id: str | None = None,
        _type: str | None = None,
        addr: str | None = None,
        skipme: bool | None = None,
        laddr: str | None = None,
        user: str | None = None,
        maxage: int | None = None,
        **kwargs,
    ) -> (int | bool) | Awaitable[int | bool]:
        """
        Disconnects client(s) using a variety of filter options
        :param _id: Kills a client by its unique ID field
        :param _type: Kills a client by type where type is one of 'normal',
        'master', 'slave' or 'pubsub'
        :param addr: Kills a client by its 'address:port'
        :param skipme: If True, then the client calling the command
        will not get killed even if it is identified by one of the filter
        options. If skipme is not provided, the server defaults to skipme=True
        :param laddr: Kills a client by its 'local (bind) address:port'
        :param user: Kills a client for a specific user name
        :param maxage: Kills clients that are older than the specified age in seconds
        """
        args = []
        if _type is not None:
            client_types = ("normal", "master", "slave", "pubsub")
            if str(_type).lower() not in client_types:
                raise DataError(f"CLIENT KILL type must be one of {client_types!r}")
            args.extend((b"TYPE", _type))
        if skipme is not None:
            if not isinstance(skipme, bool):
                raise DataError("CLIENT KILL skipme must be a bool")
            if skipme:
                args.extend((b"SKIPME", b"YES"))
            else:
                args.extend((b"SKIPME", b"NO"))
        if _id is not None:
            args.extend((b"ID", _id))
        if addr is not None:
            args.extend((b"ADDR", addr))
        if laddr is not None:
            args.extend((b"LADDR", laddr))
        if user is not None:
            args.extend((b"USER", user))
        if maxage is not None:
            args.extend((b"MAXAGE", maxage))
        if not args:
            raise DataError(
                "CLIENT KILL <filter> <value> ... ... <filter> "
                "<value> must specify at least one filter"
            )
        return self.execute_command("CLIENT KILL", *args, **kwargs)

    @overload
    def client_info(self: SyncClientProtocol, **kwargs) -> dict[str, str | int]: ...

    @overload
    def client_info(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[dict[str, str | int]]: ...

    def client_info(
        self, **kwargs
    ) -> dict[str, str | int] | Awaitable[dict[str, str | int]]:
        """
        Returns information and statistics about the current
        client connection.

        For more information see https://valkey.io/commands/client-info
        """
        return self.execute_command("CLIENT INFO", **kwargs)

    @overload
    def client_list(
        self: SyncClientProtocol,
        _type: str | None = None,
        client_id: list[EncodableT] = [],
        **kwargs,
    ) -> list[dict[str, str]]: ...

    @overload
    def client_list(
        self: AsyncClientProtocol,
        _type: str | None = None,
        client_id: list[EncodableT] = [],
        **kwargs,
    ) -> Awaitable[list[dict[str, str]]]: ...

    def client_list(
        self, _type: str | None = None, client_id: list[EncodableT] = [], **kwargs
    ) -> list[dict[str, str]] | Awaitable[list[dict[str, str]]]:
        """
        Returns a list of currently connected clients.
        If type of client specified, only that type will be returned.

        :param _type: optional. one of the client types (normal, master,
         replica, pubsub)
        :param client_id: optional. a list of client ids

        For more information see https://valkey.io/commands/client-list
        """
        args = []
        if _type is not None:
            client_types = ("normal", "master", "replica", "pubsub")
            if str(_type).lower() not in client_types:
                raise DataError(f"CLIENT LIST _type must be one of {client_types!r}")
            args.append(b"TYPE")
            args.append(_type)
        if not isinstance(client_id, list):
            raise DataError("client_id must be a list")
        if client_id:
            args.append(b"ID")
            args.append(" ".join(client_id))
        return self.execute_command("CLIENT LIST", *args, **kwargs)

    @overload
    def client_getname(self: SyncClientProtocol, **kwargs) -> StringTypeT | None: ...

    @overload
    def client_getname(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[StringTypeT | None]: ...

    def client_getname(
        self, **kwargs
    ) -> StringTypeT | None | Awaitable[StringTypeT | None]:
        """
        Returns the current connection name

        For more information see https://valkey.io/commands/client-getname
        """
        return self.execute_command("CLIENT GETNAME", **kwargs)

    @overload
    def client_getredir(self: SyncClientProtocol, **kwargs) -> int: ...

    @overload
    def client_getredir(self: AsyncClientProtocol, **kwargs) -> Awaitable[int]: ...

    def client_getredir(self, **kwargs) -> int | Awaitable[int]:
        """
        Returns the ID (an integer) of the client to whom we are
        redirecting tracking notifications.

        see: https://valkey.io/commands/client-getredir
        """
        return self.execute_command("CLIENT GETREDIR", **kwargs)

    # TODO: client_capa could use bool_ok
    @overload
    def client_capa(
        self: SyncClientProtocol, *capabilities: str, **kwargs
    ) -> StringTypeT: ...

    @overload
    def client_capa(
        self: AsyncClientProtocol, *capabilities: str, **kwargs
    ) -> Awaitable[StringTypeT]: ...

    def client_capa(
        self, *capabilities: str, **kwargs
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Declare client capabilities for the current connection.

        See https://valkey.io/commands/client-capa
        """
        return self.execute_command("CLIENT CAPA", *capabilities, **kwargs)

    # TODO: client_reply could use bool_ok
    @overload
    def client_reply(
        self: SyncClientProtocol, reply: Literal["ON", "OFF", "SKIP"], **kwargs
    ) -> StringTypeT: ...

    @overload
    def client_reply(
        self: AsyncClientProtocol, reply: Literal["ON", "OFF", "SKIP"], **kwargs
    ) -> Awaitable[StringTypeT]: ...

    def client_reply(
        self, reply: Literal["ON", "OFF", "SKIP"], **kwargs
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Enable and disable valkey server replies.

        ``reply`` Must be ON OFF or SKIP,
        ON - The default most with server replies to commands
        OFF - Disable server responses to commands
        SKIP - Skip the response of the immediately following command.

        Note: When setting OFF or SKIP replies, you will need a client object
        with a timeout specified in seconds, and will need to catch the
        TimeoutError.
        The test_client_reply unit test illustrates this, and
        conftest.py has a client with a timeout.

        See https://valkey.io/commands/client-reply
        """
        replies = ["ON", "OFF", "SKIP"]
        if reply not in replies:
            raise DataError(f"CLIENT REPLY must be one of {replies!r}")
        return self.execute_command("CLIENT REPLY", reply, **kwargs)

    @overload
    def client_id(self: SyncClientProtocol, **kwargs) -> int: ...

    @overload
    def client_id(self: AsyncClientProtocol, **kwargs) -> Awaitable[int]: ...

    def client_id(self, **kwargs) -> int | Awaitable[int]:
        """
        Returns the current connection id

        For more information see https://valkey.io/commands/client-id
        """
        return self.execute_command("CLIENT ID", **kwargs)

    @overload
    def client_tracking_on(
        self: SyncClientProtocol,
        clientid: int | None = None,
        prefix: Sequence[KeyT] = [],
        bcast: bool = False,
        optin: bool = False,
        optout: bool = False,
        noloop: bool = False,
    ) -> StringTypeT: ...

    @overload
    def client_tracking_on(
        self: AsyncClientProtocol,
        clientid: int | None = None,
        prefix: Sequence[KeyT] = [],
        bcast: bool = False,
        optin: bool = False,
        optout: bool = False,
        noloop: bool = False,
    ) -> Awaitable[StringTypeT]: ...

    def client_tracking_on(
        self,
        clientid: int | None = None,
        prefix: Sequence[KeyT] = [],
        bcast: bool = False,
        optin: bool = False,
        optout: bool = False,
        noloop: bool = False,
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Turn on the tracking mode.
        For more information about the options look at client_tracking func.

        See https://valkey.io/commands/client-tracking
        """
        return self.client_tracking(
            True, clientid, prefix, bcast, optin, optout, noloop
        )

    @overload
    def client_tracking_off(
        self: SyncClientProtocol,
        clientid: int | None = None,
        prefix: Sequence[KeyT] = [],
        bcast: bool = False,
        optin: bool = False,
        optout: bool = False,
        noloop: bool = False,
    ) -> StringTypeT: ...

    @overload
    def client_tracking_off(
        self: AsyncClientProtocol,
        clientid: int | None = None,
        prefix: Sequence[KeyT] = [],
        bcast: bool = False,
        optin: bool = False,
        optout: bool = False,
        noloop: bool = False,
    ) -> Awaitable[StringTypeT]: ...

    def client_tracking_off(
        self,
        clientid: int | None = None,
        prefix: Sequence[KeyT] = [],
        bcast: bool = False,
        optin: bool = False,
        optout: bool = False,
        noloop: bool = False,
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Turn off the tracking mode.
        For more information about the options look at client_tracking func.

        See https://valkey.io/commands/client-tracking
        """
        return self.client_tracking(
            False, clientid, prefix, bcast, optin, optout, noloop
        )

    # TODO: client_tracking could use bool_ok
    @overload
    def client_tracking(
        self: SyncClientProtocol,
        on: bool = True,
        clientid: int | None = None,
        prefix: Sequence[KeyT] = [],
        bcast: bool = False,
        optin: bool = False,
        optout: bool = False,
        noloop: bool = False,
        **kwargs,
    ) -> StringTypeT: ...

    @overload
    def client_tracking(
        self: AsyncClientProtocol,
        on: bool = True,
        clientid: int | None = None,
        prefix: Sequence[KeyT] = [],
        bcast: bool = False,
        optin: bool = False,
        optout: bool = False,
        noloop: bool = False,
        **kwargs,
    ) -> Awaitable[StringTypeT]: ...

    def client_tracking(
        self,
        on: bool = True,
        clientid: int | None = None,
        prefix: Sequence[KeyT] = [],
        bcast: bool = False,
        optin: bool = False,
        optout: bool = False,
        noloop: bool = False,
        **kwargs,
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Enables the tracking feature of the Valkey server, that is used
        for server assisted client side caching.

        ``on`` indicate for tracking on or tracking off. The default is on.

        ``clientid`` send invalidation messages to the connection with
        the specified ID.

        ``bcast`` enable tracking in broadcasting mode. In this mode
        invalidation messages are reported for all the prefixes
        specified, regardless of the keys requested by the connection.

        ``optin``  when broadcasting is NOT active, normally don't track
        keys in read only commands, unless they are called immediately
        after a CLIENT CACHING yes command.

        ``optout`` when broadcasting is NOT active, normally track keys in
        read only commands, unless they are called immediately after a
        CLIENT CACHING no command.

        ``noloop`` don't send notifications about keys modified by this
        connection itself.

        ``prefix``  for broadcasting, register a given key prefix, so that
        notifications will be provided only for keys starting with this string.

        See https://valkey.io/commands/client-tracking
        """

        if len(prefix) != 0 and bcast is False:
            raise DataError("Prefix can only be used with bcast")

        pieces = ["ON"] if on else ["OFF"]
        if clientid is not None:
            pieces.extend(["REDIRECT", clientid])
        for p in prefix:
            pieces.extend(["PREFIX", p])
        if bcast:
            pieces.append("BCAST")
        if optin:
            pieces.append("OPTIN")
        if optout:
            pieces.append("OPTOUT")
        if noloop:
            pieces.append("NOLOOP")

        return self.execute_command("CLIENT TRACKING", *pieces)

    @overload
    def client_trackinginfo(
        self: SyncClientProtocol, **kwargs
    ) -> list[Any] | dict[StringTypeT, Any]: ...

    @overload
    def client_trackinginfo(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[list[Any] | dict[StringTypeT, Any]]: ...

    def client_trackinginfo(
        self, **kwargs
    ) -> (
        list[Any]
        | dict[StringTypeT, Any]
        | Awaitable[list[Any] | dict[StringTypeT, Any]]
    ):
        """
        Returns the information about the current client connection's
        use of the server assisted client side cache.

        See https://valkey.io/commands/client-trackinginfo
        """
        return self.execute_command("CLIENT TRACKINGINFO", **kwargs)

    @overload
    def client_setname(
        self: SyncClientProtocol, name: str, **kwargs
    ) -> Literal[True]: ...

    @overload
    def client_setname(
        self: AsyncClientProtocol, name: str, **kwargs
    ) -> Awaitable[Literal[True]]: ...

    def client_setname(
        self, name: str, **kwargs
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Sets the current connection name

        For more information see https://valkey.io/commands/client-setname

        .. note::
           This method sets client name only for **current** connection.

           If you want to set a common name for all connections managed
           by this client, use ``client_name`` constructor argument.
        """
        return self.execute_command("CLIENT SETNAME", name, **kwargs)

    @overload
    def client_setinfo(
        self: SyncClientProtocol, attr: str, value: str, **kwargs
    ) -> Literal[True]: ...

    @overload
    def client_setinfo(
        self: AsyncClientProtocol, attr: str, value: str, **kwargs
    ) -> Awaitable[Literal[True]]: ...

    def client_setinfo(
        self, attr: str, value: str, **kwargs
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Sets the current connection library name or version
        For mor information see https://valkey.io/commands/client-setinfo
        """
        return self.execute_command("CLIENT SETINFO", attr, value, **kwargs)

    @overload
    def client_unblock(
        self: SyncClientProtocol, client_id: int, error: bool = False, **kwargs
    ) -> bool: ...

    @overload
    def client_unblock(
        self: AsyncClientProtocol, client_id: int, error: bool = False, **kwargs
    ) -> Awaitable[bool]: ...

    def client_unblock(
        self, client_id: int, error: bool = False, **kwargs
    ) -> bool | Awaitable[bool]:
        """
        Unblocks a connection by its client id.
        If ``error`` is True, unblocks the client with a special error message.
        If ``error`` is False (default), the client is unblocked using the
        regular timeout mechanism.

        For more information see https://valkey.io/commands/client-unblock
        """
        args = ["CLIENT UNBLOCK", int(client_id)]
        if error:
            args.append(b"ERROR")
        return self.execute_command(*args, **kwargs)

    @overload
    def client_pause(
        self: SyncClientProtocol, timeout: int, all: bool = True, **kwargs
    ) -> Literal[True]: ...

    @overload
    def client_pause(
        self: AsyncClientProtocol, timeout: int, all: bool = True, **kwargs
    ) -> Awaitable[Literal[True]]: ...

    def client_pause(
        self, timeout: int, all: bool = True, **kwargs
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Suspend all the Valkey clients for the specified amount of time.


        For more information see https://valkey.io/commands/client-pause

        :param timeout: milliseconds to pause clients
        :param all: If true (default) all client commands are blocked.
            otherwise, clients are only blocked if they attempt to execute
            a write command.

        For the WRITE mode, some commands have special behavior:
        EVAL/EVALSHA: Will block client for all scripts.
        PUBLISH: Will block client.
        PFCOUNT: Will block client.
        WAIT: Acknowledgments will be delayed, so this command will
        appear blocked.
        """
        args = ["CLIENT PAUSE", str(timeout)]
        if not isinstance(timeout, int):
            raise DataError("CLIENT PAUSE timeout must be an integer")
        if not all:
            args.append("WRITE")
        return self.execute_command(*args, **kwargs)

    # TODO: client_unpause could use bool_ok
    @overload
    def client_unpause(self: SyncClientProtocol, **kwargs) -> StringTypeT: ...

    @overload
    def client_unpause(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[StringTypeT]: ...

    def client_unpause(self, **kwargs) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Unpause all valkey clients

        For more information see https://valkey.io/commands/client-unpause
        """
        return self.execute_command("CLIENT UNPAUSE", **kwargs)

    # TODO: client_no_evict could use bool_ok
    @overload
    def client_no_evict(
        self: SyncClientProtocol, mode: Literal["ON", "OFF"]
    ) -> StringTypeT: ...

    @overload
    def client_no_evict(
        self: AsyncClientProtocol, mode: Literal["ON", "OFF"]
    ) -> Awaitable[StringTypeT]: ...

    def client_no_evict(
        self, mode: Literal["ON", "OFF"]
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Sets the client eviction mode for the current connection.

        For more information see https://valkey.io/commands/client-no-evict
        """
        return self.execute_command("CLIENT NO-EVICT", mode)

    # TODO: client_no_touch could use bool_ok
    @overload
    def client_no_touch(
        self: SyncClientProtocol, mode: Literal["ON", "OFF"]
    ) -> StringTypeT: ...

    @overload
    def client_no_touch(
        self: AsyncClientProtocol, mode: Literal["ON", "OFF"]
    ) -> Awaitable[StringTypeT]: ...

    def client_no_touch(
        self, mode: Literal["ON", "OFF"]
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        # The command controls whether commands sent by the client will alter
        # the LRU/LFU of the keys they access.
        # When turned on, the current client will not change LFU/LRU stats,
        # unless it sends the TOUCH command.

        For more information see https://valkey.io/commands/client-no-touch
        """
        return self.execute_command("CLIENT NO-TOUCH", mode)

    @overload
    def command(self: SyncClientProtocol, **kwargs) -> dict[str, dict[str, Any]]: ...

    @overload
    def command(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[dict[str, dict[str, Any]]]: ...

    def command(
        self, **kwargs
    ) -> dict[str, dict[str, Any]] | Awaitable[dict[str, dict[str, Any]]]:
        """
        Returns dict reply of details about all Valkey commands.

        For more information see https://valkey.io/commands/command
        """
        return self.execute_command("COMMAND", **kwargs)

    def command_info(self, **kwargs) -> NoReturn:
        raise NotImplementedError(
            "COMMAND INFO is intentionally not implemented in the client."
        )

    @overload
    def command_count(self: SyncClientProtocol, **kwargs) -> int: ...

    @overload
    def command_count(self: AsyncClientProtocol, **kwargs) -> Awaitable[int]: ...

    def command_count(self, **kwargs) -> int | Awaitable[int]:
        return self.execute_command("COMMAND COUNT", **kwargs)

    @overload
    def command_list(
        self: SyncClientProtocol,
        module: str | None = None,
        category: str | None = None,
        pattern: str | None = None,
    ) -> list[StringTypeT]: ...

    @overload
    def command_list(
        self: AsyncClientProtocol,
        module: str | None = None,
        category: str | None = None,
        pattern: str | None = None,
    ) -> Awaitable[list[StringTypeT]]: ...

    def command_list(
        self,
        module: str | None = None,
        category: str | None = None,
        pattern: str | None = None,
    ) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """
        Return an array of the server's command names.
        You can use one of the following filters:
        ``module``: get the commands that belong to the module
        ``category``: get the commands in the ACL category
        ``pattern``: get the commands that match the given pattern

        For more information see https://valkey.io/commands/command-list/
        """
        pieces = []
        if module is not None:
            pieces.extend(["MODULE", module])
        if category is not None:
            pieces.extend(["ACLCAT", category])
        if pattern is not None:
            pieces.extend(["PATTERN", pattern])

        if pieces:
            pieces.insert(0, "FILTERBY")

        return self.execute_command("COMMAND LIST", *pieces)

    @overload
    def command_getkeysandflags(
        self: SyncClientProtocol, *args: str
    ) -> list[list[StringTypeT | list[StringTypeT]]]: ...

    @overload
    def command_getkeysandflags(
        self: AsyncClientProtocol, *args: str
    ) -> Awaitable[list[list[StringTypeT | list[StringTypeT]]]]: ...

    def command_getkeysandflags(
        self, *args: str
    ) -> (
        list[list[StringTypeT | list[StringTypeT]]]
        | Awaitable[list[list[StringTypeT | list[StringTypeT]]]]
    ):
        """
        Returns array of keys from a full Valkey command and their usage flags.

        For more information see https://valkey.io/commands/command-getkeysandflags
        """
        return self.execute_command("COMMAND GETKEYSANDFLAGS", *args)

    def command_docs(self, *args) -> NoReturn:
        """
        This function throws a NotImplementedError since it is intentionally
        not supported.
        """
        raise NotImplementedError(
            "COMMAND DOCS is intentionally not implemented in the client."
        )

    @overload
    def config_get(
        self: SyncClientProtocol,
        pattern: PatternT = "*",
        *args: PatternT,
        **kwargs,
    ) -> dict[str, str]: ...

    @overload
    def config_get(
        self: AsyncClientProtocol,
        pattern: PatternT = "*",
        *args: PatternT,
        **kwargs,
    ) -> Awaitable[dict[str, str]]: ...

    def config_get(
        self, pattern: PatternT = "*", *args: PatternT, **kwargs
    ) -> dict[str, str] | Awaitable[dict[str, str]]:
        """
        Return a dictionary of configuration based on the ``pattern``

        For more information see https://valkey.io/commands/config-get
        """
        return self.execute_command("CONFIG GET", pattern, *args, **kwargs)

    @overload
    def config_set(
        self: SyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        *args: KeyT | EncodableT,
        **kwargs,
    ) -> Literal[True]: ...

    @overload
    def config_set(
        self: AsyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        *args: KeyT | EncodableT,
        **kwargs,
    ) -> Awaitable[Literal[True]]: ...

    def config_set(
        self,
        name: KeyT,
        value: EncodableT,
        *args: KeyT | EncodableT,
        **kwargs,
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """Set config item ``name`` with ``value``

        For more information see https://valkey.io/commands/config-set
        """
        return self.execute_command("CONFIG SET", name, value, *args, **kwargs)

    @overload
    def config_resetstat(self: SyncClientProtocol, **kwargs) -> Literal[True]: ...

    @overload
    def config_resetstat(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[Literal[True]]: ...

    def config_resetstat(self, **kwargs) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Reset runtime statistics

        For more information see https://valkey.io/commands/config-resetstat
        """
        return self.execute_command("CONFIG RESETSTAT", **kwargs)

    @overload
    def config_rewrite(self: SyncClientProtocol, **kwargs) -> StringTypeT: ...

    @overload
    def config_rewrite(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[StringTypeT]: ...

    def config_rewrite(self, **kwargs) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Rewrite config file with the minimal change to reflect running config.

        For more information see https://valkey.io/commands/config-rewrite
        """
        return self.execute_command("CONFIG REWRITE", **kwargs)

    @overload
    def dbsize(self: SyncClientProtocol, **kwargs) -> int: ...

    @overload
    def dbsize(self: AsyncClientProtocol, **kwargs) -> Awaitable[int]: ...

    def dbsize(self, **kwargs) -> int | Awaitable[int]:
        """
        Returns the number of keys in the current database

        For more information see https://valkey.io/commands/dbsize
        """
        return self.execute_command("DBSIZE", **kwargs)

    # debug_object should also be parsed in RESP3
    @overload
    def debug_object(
        self: SyncClientProtocol, key: KeyT, **kwargs
    ) -> dict[str, str | int] | StringTypeT: ...

    @overload
    def debug_object(
        self: AsyncClientProtocol, key: KeyT, **kwargs
    ) -> Awaitable[dict[str, str | int] | StringTypeT]: ...

    def debug_object(
        self, key: KeyT, **kwargs
    ) -> (
        dict[str, str | int]
        | StringTypeT
        | Awaitable[dict[str, str | int] | StringTypeT]
    ):
        """
        Returns version specific meta information about a given key

        For more information see https://valkey.io/commands/debug-object
        """
        return self.execute_command("DEBUG OBJECT", key, **kwargs)

    def debug_segfault(self, **kwargs) -> NoReturn:
        raise NotImplementedError("""
            DEBUG SEGFAULT is intentionally not implemented in the client.

            For more information see https://valkey.io/commands/debug-segfault
            """)

    @overload
    def echo(self: SyncClientProtocol, value: EncodableT, **kwargs) -> StringTypeT: ...

    @overload
    def echo(
        self: AsyncClientProtocol, value: EncodableT, **kwargs
    ) -> Awaitable[StringTypeT]: ...

    def echo(self, value: EncodableT, **kwargs) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Echo the string back from the server

        For more information see https://valkey.io/commands/echo
        """
        return self.execute_command("ECHO", value, **kwargs)

    @overload
    def flushall(
        self: SyncClientProtocol, asynchronous: bool = False, **kwargs
    ) -> Literal[True]: ...

    @overload
    def flushall(
        self: AsyncClientProtocol, asynchronous: bool = False, **kwargs
    ) -> Awaitable[Literal[True]]: ...

    def flushall(
        self, asynchronous: bool = False, **kwargs
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Delete all keys in all databases on the current host.

        ``asynchronous`` indicates whether the operation is
        executed asynchronously by the server.

        For more information see https://valkey.io/commands/flushall
        """
        args = []
        if asynchronous:
            args.append(b"ASYNC")
        return self.execute_command("FLUSHALL", *args, **kwargs)

    @overload
    def flushdb(
        self: SyncClientProtocol, asynchronous: bool = False, **kwargs
    ) -> Literal[True]: ...

    @overload
    def flushdb(
        self: AsyncClientProtocol, asynchronous: bool = False, **kwargs
    ) -> Awaitable[Literal[True]]: ...

    def flushdb(
        self, asynchronous: bool = False, **kwargs
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Delete all keys in the current database.

        ``asynchronous`` indicates whether the operation is
        executed asynchronously by the server.

        For more information see https://valkey.io/commands/flushdb
        """
        args = []
        if asynchronous:
            args.append(b"ASYNC")
        return self.execute_command("FLUSHDB", *args, **kwargs)

    @overload
    def sync(self: SyncClientProtocol) -> bytes: ...

    @overload
    def sync(self: AsyncClientProtocol) -> Awaitable[bytes]: ...

    def sync(self) -> bytes | Awaitable[bytes]:
        """
        Initiates a replication stream from the master.

        For more information see https://valkey.io/commands/sync
        """
        from valkey.client import NEVER_DECODE

        options = {}
        options[NEVER_DECODE] = []
        return self.execute_command("SYNC", **options)

    @overload
    def psync(self: SyncClientProtocol, replicationid: str, offset: int) -> bytes: ...

    @overload
    def psync(
        self: AsyncClientProtocol, replicationid: str, offset: int
    ) -> Awaitable[bytes]: ...

    def psync(self, replicationid: str, offset: int) -> bytes | Awaitable[bytes]:
        """
        Initiates a replication stream from the master.
        Newer version for `sync`.

        For more information see https://valkey.io/commands/sync
        """
        from valkey.client import NEVER_DECODE

        options = {}
        options[NEVER_DECODE] = []
        return self.execute_command("PSYNC", replicationid, offset, **options)

    @overload
    def swapdb(
        self: SyncClientProtocol, first: int, second: int, **kwargs
    ) -> Literal[True]: ...

    @overload
    def swapdb(
        self: AsyncClientProtocol, first: int, second: int, **kwargs
    ) -> Awaitable[Literal[True]]: ...

    def swapdb(
        self, first: int, second: int, **kwargs
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Swap two databases

        For more information see https://valkey.io/commands/swapdb
        """
        return self.execute_command("SWAPDB", first, second, **kwargs)

    @overload
    def select(self: SyncClientProtocol, index: int, **kwargs) -> Literal[True]: ...

    @overload
    def select(
        self: AsyncClientProtocol, index: int, **kwargs
    ) -> Awaitable[Literal[True]]: ...

    def select(self, index: int, **kwargs) -> Literal[True] | Awaitable[Literal[True]]:
        """Select the Valkey logical database at index.

        See: https://valkey.io/commands/select
        """
        return self.execute_command("SELECT", index, **kwargs)

    @overload
    def info(
        self: SyncClientProtocol, section: str | None = None, *args: str, **kwargs
    ) -> InfoData: ...

    @overload
    def info(
        self: AsyncClientProtocol,
        section: str | None = None,
        *args: str,
        **kwargs,
    ) -> Awaitable[InfoData]: ...

    def info(
        self, section: str | None = None, *args: str, **kwargs
    ) -> InfoData | Awaitable[InfoData]:
        """
        Returns a dictionary containing information about the Valkey server

        The ``section`` option can be used to select a specific section
        of information

        The section option is not supported by older versions of Valkey Server,
        and will generate ResponseError

        For more information see https://valkey.io/commands/info
        """
        if section is None:
            return self.execute_command("INFO", **kwargs)
        else:
            return self.execute_command("INFO", section, *args, **kwargs)

    @overload
    def lastsave(self: SyncClientProtocol, **kwargs) -> datetime.datetime | None: ...

    @overload
    def lastsave(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[datetime.datetime | None]: ...

    def lastsave(self, **kwargs) -> (datetime.datetime | None) | Awaitable[
        datetime.datetime | None
    ]:
        """
        Return a Python datetime object representing the last time the
        Valkey database was saved to disk

        For more information see https://valkey.io/commands/lastsave
        """
        return self.execute_command("LASTSAVE", **kwargs)

    def latency_doctor(self) -> NoReturn:
        """Raise a NotImplementedError, as the client will not support LATENCY DOCTOR.
        This function is best used within the valkey-cli.

        For more information see https://valkey.io/commands/latency-doctor
        """
        raise NotImplementedError("""
            LATENCY DOCTOR is intentionally not implemented in the client.

            For more information see https://valkey.io/commands/latency-doctor
            """)

    def latency_graph(self) -> NoReturn:
        """Raise a NotImplementedError, as the client will not support LATENCY GRAPH.
        This function is best used within the valkey-cli.

        For more information see https://valkey.io/commands/latency-graph.
        """
        raise NotImplementedError("""
            LATENCY GRAPH is intentionally not implemented in the client.

            For more information see https://valkey.io/commands/latency-graph
            """)

    @overload
    def lolwut(
        self: SyncClientProtocol, *version_numbers: str | float, **kwargs
    ) -> StringTypeT: ...

    @overload
    def lolwut(
        self: AsyncClientProtocol, *version_numbers: str | float, **kwargs
    ) -> Awaitable[StringTypeT]: ...

    def lolwut(
        self, *version_numbers: str | float, **kwargs
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Get the Valkey version and a piece of generative computer art

        See: https://valkey.io/commands/lolwut
        """
        if version_numbers:
            return self.execute_command("LOLWUT VERSION", *version_numbers, **kwargs)
        else:
            return self.execute_command("LOLWUT", **kwargs)

    @overload
    def reset(self: SyncClientProtocol) -> StringTypeT: ...

    @overload
    def reset(self: AsyncClientProtocol) -> Awaitable[StringTypeT]: ...

    def reset(self) -> StringTypeT | Awaitable[StringTypeT]:
        """Perform a full reset on the connection's server side context.

        See: https://valkey.io/commands/reset
        """
        return self.execute_command("RESET")

    @overload
    def migrate(
        self: SyncClientProtocol,
        host: str,
        port: int,
        keys: KeysT,
        destination_db: int,
        timeout: int,
        copy: bool = False,
        replace: bool = False,
        auth: str | None = None,
        **kwargs,
    ) -> StringTypeT: ...

    @overload
    def migrate(
        self: AsyncClientProtocol,
        host: str,
        port: int,
        keys: KeysT,
        destination_db: int,
        timeout: int,
        copy: bool = False,
        replace: bool = False,
        auth: str | None = None,
        **kwargs,
    ) -> Awaitable[StringTypeT]: ...

    def migrate(
        self,
        host: str,
        port: int,
        keys: KeysT,
        destination_db: int,
        timeout: int,
        copy: bool = False,
        replace: bool = False,
        auth: str | None = None,
        **kwargs,
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Migrate 1 or more keys from the current Valkey server to a different
        server specified by the ``host``, ``port`` and ``destination_db``.

        The ``timeout``, specified in milliseconds, indicates the maximum
        time the connection between the two servers can be idle before the
        command is interrupted.

        If ``copy`` is True, the specified ``keys`` are NOT deleted from
        the source server.

        If ``replace`` is True, this operation will overwrite the keys
        on the destination server if they exist.

        If ``auth`` is specified, authenticate to the destination server with
        the password provided.

        For more information see https://valkey.io/commands/migrate
        """
        keys = list_or_args(keys, [])
        if not keys:
            raise DataError("MIGRATE requires at least one key")
        pieces = []
        if copy:
            pieces.append(b"COPY")
        if replace:
            pieces.append(b"REPLACE")
        if auth:
            pieces.append(b"AUTH")
            pieces.append(auth)
        pieces.append(b"KEYS")
        pieces.extend(keys)
        return self.execute_command(
            "MIGRATE", host, port, "", destination_db, timeout, *pieces, **kwargs
        )

    @overload
    def object(
        self: SyncClientProtocol, infotype: str, key: KeyT, **kwargs
    ) -> StringTypeT | int | None: ...

    @overload
    def object(
        self: AsyncClientProtocol, infotype: str, key: KeyT, **kwargs
    ) -> Awaitable[StringTypeT | int | None]: ...

    def object(
        self, infotype: str, key: KeyT, **kwargs
    ) -> StringTypeT | int | None | Awaitable[StringTypeT | int | None]:
        """
        Return the encoding, idletime, or refcount about the key
        """
        return self.execute_command(
            "OBJECT", infotype, key, infotype=infotype, **kwargs
        )

    def memory_doctor(self, **kwargs) -> NoReturn:
        raise NotImplementedError("""
            MEMORY DOCTOR is intentionally not implemented in the client.

            For more information see https://valkey.io/commands/memory-doctor
            """)

    def memory_help(self, **kwargs) -> NoReturn:
        raise NotImplementedError("""
            MEMORY HELP is intentionally not implemented in the client.

            For more information see https://valkey.io/commands/memory-help
            """)

    @overload
    def memory_stats(self: SyncClientProtocol, **kwargs) -> MemoryStatsData: ...

    @overload
    def memory_stats(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[MemoryStatsData]: ...

    def memory_stats(self, **kwargs) -> MemoryStatsData | Awaitable[MemoryStatsData]:
        """
        Return a dictionary of memory stats

        For more information see https://valkey.io/commands/memory-stats
        """
        return self.execute_command("MEMORY STATS", **kwargs)

    @overload
    def memory_malloc_stats(self: SyncClientProtocol, **kwargs) -> StringTypeT: ...

    @overload
    def memory_malloc_stats(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[StringTypeT]: ...

    def memory_malloc_stats(self, **kwargs) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Return an internal statistics report from the memory allocator.

        See: https://valkey.io/commands/memory-malloc-stats
        """
        return self.execute_command("MEMORY MALLOC-STATS", **kwargs)

    @overload
    def memory_usage(
        self: SyncClientProtocol, key: KeyT, samples: Union[int, None] = None, **kwargs
    ) -> int | None: ...

    @overload
    def memory_usage(
        self: AsyncClientProtocol, key: KeyT, samples: Union[int, None] = None, **kwargs
    ) -> Awaitable[int | None]: ...

    def memory_usage(self, key: KeyT, samples: Union[int, None] = None, **kwargs) -> (
        int | None
    ) | Awaitable[int | None]:
        """
        Return the total memory usage for key, its value and associated
        administrative overheads.

        For nested data structures, ``samples`` is the number of elements to
        sample. If left unspecified, the server's default is 5. Use 0 to sample
        all elements.

        For more information see https://valkey.io/commands/memory-usage
        """
        args = []
        if isinstance(samples, int):
            args.extend([b"SAMPLES", samples])
        return self.execute_command("MEMORY USAGE", key, *args, **kwargs)

    @overload
    def memory_purge(self: SyncClientProtocol, **kwargs) -> Literal[True]: ...

    @overload
    def memory_purge(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[Literal[True]]: ...

    def memory_purge(self, **kwargs) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Attempts to purge dirty pages for reclamation by allocator

        For more information see https://valkey.io/commands/memory-purge
        """
        return self.execute_command("MEMORY PURGE", **kwargs)

    def latency_histogram(self, *args) -> NoReturn:
        """
        This function throws a NotImplementedError since it is intentionally
        not supported.
        """
        raise NotImplementedError(
            "LATENCY HISTOGRAM is intentionally not implemented in the client."
        )

    @overload
    def latency_history(self: SyncClientProtocol, event: str) -> list[list[int]]: ...

    @overload
    def latency_history(
        self: AsyncClientProtocol, event: str
    ) -> Awaitable[list[list[int]]]: ...

    def latency_history(
        self, event: str
    ) -> list[list[int]] | Awaitable[list[list[int]]]:
        """
        Returns the raw data of the ``event``'s latency spikes time series.

        For more information see https://valkey.io/commands/latency-history
        """
        return self.execute_command("LATENCY HISTORY", event)

    @overload
    def latency_latest(self: SyncClientProtocol) -> list[list[StringTypeT | int]]: ...

    @overload
    def latency_latest(
        self: AsyncClientProtocol,
    ) -> Awaitable[list[list[StringTypeT | int]]]: ...

    def latency_latest(
        self,
    ) -> list[list[StringTypeT | int]] | Awaitable[list[list[StringTypeT | int]]]:
        """
        Reports the latest latency events logged.

        For more information see https://valkey.io/commands/latency-latest
        """
        return self.execute_command("LATENCY LATEST")

    @overload
    def latency_reset(self: SyncClientProtocol, *events: str) -> int: ...

    @overload
    def latency_reset(self: AsyncClientProtocol, *events: str) -> Awaitable[int]: ...

    def latency_reset(self, *events: str) -> int | Awaitable[int]:
        """
        Resets the latency spikes time series of all, or only some, events.

        For more information see https://valkey.io/commands/latency-reset
        """
        return self.execute_command("LATENCY RESET", *events)

    @overload
    def ping(self: SyncClientProtocol, **kwargs) -> bool: ...

    @overload
    def ping(self: AsyncClientProtocol, **kwargs) -> Awaitable[bool]: ...

    def ping(self, **kwargs) -> bool | Awaitable[bool]:
        """
        Ping the Valkey server

        For more information see https://valkey.io/commands/ping
        """
        return self.execute_command("PING", **kwargs)

    @overload
    def quit(self: SyncClientProtocol, **kwargs) -> Literal[True]: ...

    @overload
    def quit(self: AsyncClientProtocol, **kwargs) -> Awaitable[Literal[True]]: ...

    def quit(self, **kwargs) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Ask the server to close the connection.

        For more information see https://valkey.io/commands/quit
        """
        return self.execute_command("QUIT", **kwargs)

    # TODO: replicaof could use bool_ok
    @overload
    def replicaof(self: SyncClientProtocol, *args, **kwargs) -> StringTypeT: ...

    @overload
    def replicaof(
        self: AsyncClientProtocol, *args, **kwargs
    ) -> Awaitable[StringTypeT]: ...

    def replicaof(self, *args, **kwargs) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Update the replication settings of a valkey replica, on the fly.

        Examples of valid arguments include:

        NO ONE (set no replication)
        host port (set to the host and port of a valkey server)

        For more information see  https://valkey.io/commands/replicaof
        """
        return self.execute_command("REPLICAOF", *args, **kwargs)

    @overload
    def save(self: SyncClientProtocol, **kwargs) -> Literal[True]: ...

    @overload
    def save(self: AsyncClientProtocol, **kwargs) -> Awaitable[Literal[True]]: ...

    def save(self, **kwargs) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Tell the Valkey server to save its data to disk,
        blocking until the save is complete

        For more information see https://valkey.io/commands/save
        """
        return self.execute_command("SAVE", **kwargs)

    def shutdown(
        self,
        save: bool = False,
        nosave: bool = False,
        now: bool = False,
        force: bool = False,
        abort: bool = False,
        **kwargs,
    ) -> None:
        """Shutdown the Valkey server.  If Valkey has persistence configured,
        data will be flushed before shutdown.
        It is possible to specify modifiers to alter the behavior of the command:
        ``save`` will force a DB saving operation even if no save points are configured.
        ``nosave`` will prevent a DB saving operation even if one or more save points
        are configured.
        ``now`` skips waiting for lagging replicas, i.e. it bypasses the first step in
        the shutdown sequence.
        ``force`` ignores any errors that would normally prevent the server from exiting
        ``abort`` cancels an ongoing shutdown and cannot be combined with other flags.

        For more information see https://valkey.io/commands/shutdown
        """
        if save and nosave:
            raise DataError("SHUTDOWN save and nosave cannot both be set")
        args = ["SHUTDOWN"]
        if save:
            args.append("SAVE")
        if nosave:
            args.append("NOSAVE")
        if now:
            args.append("NOW")
        if force:
            args.append("FORCE")
        if abort:
            args.append("ABORT")
        try:
            self.execute_command(*args, **kwargs)
        except ConnectionError:
            # a ConnectionError here is expected
            return
        raise ValkeyError("SHUTDOWN seems to have failed.")

    @overload
    def slaveof(
        self: SyncClientProtocol,
        host: str | None = None,
        port: int | None = None,
        **kwargs,
    ) -> Literal[True]: ...

    @overload
    def slaveof(
        self: AsyncClientProtocol,
        host: str | None = None,
        port: int | None = None,
        **kwargs,
    ) -> Awaitable[Literal[True]]: ...

    def slaveof(
        self, host: str | None = None, port: int | None = None, **kwargs
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Set the server to be a replicated slave of the instance identified
        by the ``host`` and ``port``. If called without arguments, the
        instance is promoted to a master instead.

        For more information see https://valkey.io/commands/slaveof
        """
        if host is None and port is None:
            return self.execute_command("SLAVEOF", b"NO", b"ONE", **kwargs)
        return self.execute_command("SLAVEOF", host, port, **kwargs)

    @overload
    def slowlog_get(
        self: SyncClientProtocol, num: int | None = None, **kwargs
    ) -> list[dict[str, int | bytes]]: ...

    @overload
    def slowlog_get(
        self: AsyncClientProtocol, num: int | None = None, **kwargs
    ) -> Awaitable[list[dict[str, int | bytes]]]: ...

    def slowlog_get(
        self, num: int | None = None, **kwargs
    ) -> list[dict[str, int | bytes]] | Awaitable[list[dict[str, int | bytes]]]:
        """
        Get the entries from the slowlog. If ``num`` is specified, get the
        most recent ``num`` items.

        For more information see https://valkey.io/commands/slowlog-get
        """
        from valkey.client import NEVER_DECODE

        args = ["SLOWLOG GET"]
        if num is not None:
            args.append(num)
        decode_responses = self.get_connection_kwargs().get("decode_responses", False)
        if decode_responses is True:
            kwargs[NEVER_DECODE] = []
        return self.execute_command(*args, **kwargs)

    @overload
    def slowlog_len(self: SyncClientProtocol, **kwargs) -> int: ...

    @overload
    def slowlog_len(self: AsyncClientProtocol, **kwargs) -> Awaitable[int]: ...

    def slowlog_len(self, **kwargs) -> int | Awaitable[int]:
        """
        Get the number of items in the slowlog

        For more information see https://valkey.io/commands/slowlog-len
        """
        return self.execute_command("SLOWLOG LEN", **kwargs)

    @overload
    def slowlog_reset(self: SyncClientProtocol, **kwargs) -> Literal[True]: ...

    @overload
    def slowlog_reset(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[Literal[True]]: ...

    def slowlog_reset(self, **kwargs) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Remove all items in the slowlog

        For more information see https://valkey.io/commands/slowlog-reset
        """
        return self.execute_command("SLOWLOG RESET", **kwargs)

    @overload
    def time(self: SyncClientProtocol, **kwargs) -> tuple[int, int]: ...

    @overload
    def time(self: AsyncClientProtocol, **kwargs) -> Awaitable[tuple[int, int]]: ...

    def time(self, **kwargs) -> tuple[int, int] | Awaitable[tuple[int, int]]:
        """
        Returns the server time as a 2-item tuple of ints:
        (seconds since epoch, microseconds into this second).

        For more information see https://valkey.io/commands/time
        """
        return self.execute_command("TIME", **kwargs)

    @overload
    def wait(
        self: SyncClientProtocol, num_replicas: int, timeout: int, **kwargs
    ) -> int: ...

    @overload
    def wait(
        self: AsyncClientProtocol, num_replicas: int, timeout: int, **kwargs
    ) -> Awaitable[int]: ...

    def wait(self, num_replicas: int, timeout: int, **kwargs) -> int | Awaitable[int]:
        """
        Valkey synchronous replication
        That returns the number of replicas that processed the query when
        we finally have at least ``num_replicas``, or when the ``timeout`` was
        reached.

        For more information see https://valkey.io/commands/wait
        """
        return self.execute_command("WAIT", num_replicas, timeout, **kwargs)

    @overload
    def waitaof(
        self: SyncClientProtocol,
        num_local: int,
        num_replicas: int,
        timeout: int,
        **kwargs,
    ) -> list[int]: ...

    @overload
    def waitaof(
        self: AsyncClientProtocol,
        num_local: int,
        num_replicas: int,
        timeout: int,
        **kwargs,
    ) -> Awaitable[list[int]]: ...

    def waitaof(
        self, num_local: int, num_replicas: int, timeout: int, **kwargs
    ) -> list[int] | Awaitable[list[int]]:
        """
        This command blocks the current client until all previous write
        commands by that client are acknowledged as having been fsynced
        to the AOF of the local Valkey and/or at least the specified number
        of replicas.

        For more information see https://valkey.io/commands/waitaof
        """
        return self.execute_command(
            "WAITAOF", num_local, num_replicas, timeout, **kwargs
        )

    def hello(self) -> NoReturn:
        """
        This function throws a NotImplementedError since it is intentionally
        not supported.
        """
        raise NotImplementedError(
            "HELLO is intentionally not implemented in the client."
        )

    def failover(self) -> NoReturn:
        """
        This function throws a NotImplementedError since it is intentionally
        not supported.
        """
        raise NotImplementedError(
            "FAILOVER is intentionally not implemented in the client."
        )


class AsyncManagementCommands(ManagementCommands):
    async def command_info(self, **kwargs) -> NoReturn:
        super().command_info(**kwargs)

    async def debug_segfault(self, **kwargs) -> NoReturn:
        super().debug_segfault(**kwargs)

    async def memory_doctor(self, **kwargs) -> NoReturn:
        super().memory_doctor(**kwargs)

    async def memory_help(self, **kwargs) -> NoReturn:
        super().memory_help(**kwargs)

    async def shutdown(
        self,
        save: bool = False,
        nosave: bool = False,
        now: bool = False,
        force: bool = False,
        abort: bool = False,
        **kwargs,
    ) -> None:
        """Shutdown the Valkey server.  If Valkey has persistence configured,
        data will be flushed before shutdown.  If the "save" option is set,
        a data flush will be attempted even if there is no persistence
        configured.  If the "nosave" option is set, no data flush will be
        attempted.  The "save" and "nosave" options cannot both be set.

        For more information see https://valkey.io/commands/shutdown
        """
        if save and nosave:
            raise DataError("SHUTDOWN save and nosave cannot both be set")
        args = ["SHUTDOWN"]
        if save:
            args.append("SAVE")
        if nosave:
            args.append("NOSAVE")
        if now:
            args.append("NOW")
        if force:
            args.append("FORCE")
        if abort:
            args.append("ABORT")
        try:
            await self.execute_command(*args, **kwargs)
        except ConnectionError:
            # a ConnectionError here is expected
            return
        raise ValkeyError("SHUTDOWN seems to have failed.")


_BitFieldAsyncT = TypeVar("_BitFieldAsyncT", Literal[True], Literal[False])


class BitFieldOperation(Generic[_BitFieldAsyncT]):
    """
    Command builder for BITFIELD commands.
    """

    def __init__(
        self,
        client: "Valkey | AsyncValkey",
        key: str,
        default_overflow: str | None = None,
    ):
        self.client = client
        self.key = key
        self._default_overflow = default_overflow
        # for typing purposes, run the following in constructor and in reset()
        self.operations: list[tuple[EncodableT, ...]] = []
        self._last_overflow = "WRAP"
        self.reset()

    def reset(self):
        """
        Reset the state of the instance to when it was constructed
        """
        self.operations = []
        self._last_overflow = "WRAP"
        self.overflow(self._default_overflow or self._last_overflow)

    def overflow(self, overflow: str) -> "BitFieldOperation[_BitFieldAsyncT]":
        """
        Update the overflow algorithm of successive INCRBY operations
        :param overflow: Overflow algorithm, one of WRAP, SAT, FAIL. See the
            Valkey docs for descriptions of these algorithms.
        :returns: a :py:class:`BitFieldOperation` instance.
        """
        overflow = overflow.upper()
        if overflow != self._last_overflow:
            self._last_overflow = overflow
            self.operations.append(("OVERFLOW", overflow))
        return self

    def incrby(
        self,
        fmt: str,
        offset: BitfieldOffsetT,
        increment: int,
        overflow: str | None = None,
    ) -> "BitFieldOperation[_BitFieldAsyncT]":
        """
        Increment a bitfield by a given amount.
        :param fmt: format-string for the bitfield being updated, e.g. 'u8'
            for an unsigned 8-bit integer.
        :param offset: offset (in number of bits). If prefixed with a
            '#', this is an offset multiplier, e.g. given the arguments
            fmt='u8', offset='#2', the offset will be 16.
        :param int increment: value to increment the bitfield by.
        :param str overflow: overflow algorithm. Defaults to WRAP, but other
            acceptable values are SAT and FAIL. See the Valkey docs for
            descriptions of these algorithms.
        :returns: a :py:class:`BitFieldOperation` instance.
        """
        if overflow is not None:
            self.overflow(overflow)

        self.operations.append(("INCRBY", fmt, offset, increment))
        return self

    def get(
        self, fmt: str, offset: BitfieldOffsetT
    ) -> "BitFieldOperation[_BitFieldAsyncT]":
        """
        Get the value of a given bitfield.
        :param fmt: format-string for the bitfield being read, e.g. 'u8' for
            an unsigned 8-bit integer.
        :param offset: offset (in number of bits). If prefixed with a
            '#', this is an offset multiplier, e.g. given the arguments
            fmt='u8', offset='#2', the offset will be 16.
        :returns: a :py:class:`BitFieldOperation` instance.
        """
        self.operations.append(("GET", fmt, offset))
        return self

    def set(
        self, fmt: str, offset: BitfieldOffsetT, value: int
    ) -> "BitFieldOperation[_BitFieldAsyncT]":
        """
        Set the value of a given bitfield.
        :param fmt: format-string for the bitfield being read, e.g. 'u8' for
            an unsigned 8-bit integer.
        :param offset: offset (in number of bits). If prefixed with a
            '#', this is an offset multiplier, e.g. given the arguments
            fmt='u8', offset='#2', the offset will be 16.
        :param int value: value to set at the given position.
        :returns: a :py:class:`BitFieldOperation` instance.
        """
        self.operations.append(("SET", fmt, offset, value))
        return self

    @property
    def command(self):
        cmd = ["BITFIELD", self.key]
        for ops in self.operations:
            cmd.extend(ops)
        return cmd

    @overload
    def execute(self: "BitFieldOperation[Literal[False]]") -> list[int | None]: ...

    @overload
    def execute(
        self: "BitFieldOperation[Literal[True]]",
    ) -> Awaitable[list[int | None]]: ...

    def execute(self) -> list[int | None] | Awaitable[list[int | None]]:
        """
        Execute the operation(s) in a single BITFIELD command. The return value
        is a list of values corresponding to each operation. If the client
        used to create this instance was a pipeline, the list of values
        will be present within the pipeline's execute.
        """
        command = self.command
        self.reset()
        return self.client.execute_command(*command)


class BasicKeyCommands(CommandsProtocol):
    """
    Valkey basic key-based commands
    """

    @overload
    def append(self: SyncClientProtocol, key: KeyT, value: EncodableT) -> int: ...

    @overload
    def append(
        self: AsyncClientProtocol, key: KeyT, value: EncodableT
    ) -> Awaitable[int]: ...

    def append(self, key: KeyT, value: EncodableT) -> int | Awaitable[int]:
        """
        Appends the string ``value`` to the value at ``key``. If ``key``
        doesn't already exist, create it with a value of ``value``.
        Returns the new length of the value at ``key``.

        For more information see https://valkey.io/commands/append
        """
        return self.execute_command("APPEND", key, value)

    @overload
    def bitcount(
        self: SyncClientProtocol,
        key: KeyT,
        start: int | None = None,
        end: int | None = None,
        mode: str | None = None,
    ) -> int: ...

    @overload
    def bitcount(
        self: AsyncClientProtocol,
        key: KeyT,
        start: int | None = None,
        end: int | None = None,
        mode: str | None = None,
    ) -> Awaitable[int]: ...

    def bitcount(
        self,
        key: KeyT,
        start: int | None = None,
        end: int | None = None,
        mode: str | None = None,
    ) -> int | Awaitable[int]:
        """
        Returns the count of set bits in the value of ``key``.  Optional
        ``start`` and ``end`` parameters indicate which bytes to consider

        For more information see https://valkey.io/commands/bitcount
        """
        params = [key]
        if start is not None and end is not None:
            params.append(start)
            params.append(end)
        elif (start is not None and end is None) or (end is not None and start is None):
            raise DataError("Both start and end must be specified")
        if mode is not None:
            params.append(mode)
        return self.execute_command("BITCOUNT", *params, keys=[key])

    @overload
    def bitfield(
        self: SyncClientProtocol,
        key: KeyT,
        default_overflow: str | None = None,
    ) -> BitFieldOperation[Literal[False]]: ...

    @overload
    def bitfield(
        self: AsyncClientProtocol,
        key: KeyT,
        default_overflow: str | None = None,
    ) -> BitFieldOperation[Literal[True]]: ...

    def bitfield(
        self,
        key: KeyT,
        default_overflow: str | None = None,
    ) -> BitFieldOperation[Literal[False]] | BitFieldOperation[Literal[True]]:
        """
        Return a BitFieldOperation instance to conveniently construct one or
        more bitfield operations on ``key``.

        For more information see https://valkey.io/commands/bitfield
        """
        return BitFieldOperation(self, key, default_overflow=default_overflow)

    @overload
    def bitfield_ro(
        self: SyncClientProtocol,
        key: KeyT,
        encoding: str,
        offset: BitfieldOffsetT,
        items: Sequence[tuple[str, BitfieldOffsetT]] | None = None,
    ) -> list[int]: ...

    @overload
    def bitfield_ro(
        self: AsyncClientProtocol,
        key: KeyT,
        encoding: str,
        offset: BitfieldOffsetT,
        items: Sequence[tuple[str, BitfieldOffsetT]] | None = None,
    ) -> Awaitable[list[int]]: ...

    def bitfield_ro(
        self,
        key: KeyT,
        encoding: str,
        offset: BitfieldOffsetT,
        items: Sequence[tuple[str, BitfieldOffsetT]] | None = None,
    ) -> list[int] | Awaitable[list[int]]:
        """
        Return an array of the specified bitfield values
        where the first value is found using ``encoding`` and ``offset``
        parameters and remaining values are result of corresponding
        encoding/offset pairs in optional list ``items``
        Read-only variant of the BITFIELD command.

        For more information see https://valkey.io/commands/bitfield_ro
        """
        params = [key, "GET", encoding, offset]

        items = items or []
        for encoding, offset in items:
            params.extend(["GET", encoding, offset])
        return self.execute_command("BITFIELD_RO", *params, keys=[key])

    @overload
    def bitop(
        self: SyncClientProtocol, operation: str, dest: KeyT, *keys: KeyT
    ) -> int: ...

    @overload
    def bitop(
        self: AsyncClientProtocol, operation: str, dest: KeyT, *keys: KeyT
    ) -> Awaitable[int]: ...

    def bitop(self, operation: str, dest: KeyT, *keys: KeyT) -> int | Awaitable[int]:
        """
        Perform a bitwise operation using ``operation`` between ``keys`` and
        store the result in ``dest``.

        For more information see https://valkey.io/commands/bitop
        """
        return self.execute_command("BITOP", operation, dest, *keys)

    @overload
    def bitpos(
        self: SyncClientProtocol,
        key: KeyT,
        bit: int,
        start: int | None = None,
        end: int | None = None,
        mode: str | None = None,
    ) -> int: ...

    @overload
    def bitpos(
        self: AsyncClientProtocol,
        key: KeyT,
        bit: int,
        start: int | None = None,
        end: int | None = None,
        mode: str | None = None,
    ) -> Awaitable[int]: ...

    def bitpos(
        self,
        key: KeyT,
        bit: int,
        start: int | None = None,
        end: int | None = None,
        mode: str | None = None,
    ) -> int | Awaitable[int]:
        """
        Return the position of the first bit set to 1 or 0 in a string.
        ``start`` and ``end`` defines search range. The range is interpreted
        as a range of bytes and not a range of bits, so start=0 and end=2
        means to look at the first three bytes.

        For more information see https://valkey.io/commands/bitpos
        """
        if bit not in (0, 1):
            raise DataError("bit must be 0 or 1")
        params = [key, bit]

        start is not None and params.append(start)

        if start is not None and end is not None:
            params.append(end)
        elif start is None and end is not None:
            raise DataError("start argument is not set, when end is specified")

        if mode is not None:
            params.append(mode)
        return self.execute_command("BITPOS", *params, keys=[key])

    @overload
    def copy(
        self: SyncClientProtocol,
        source: str,
        destination: str,
        destination_db: int | str | None = None,
        replace: bool = False,
    ) -> bool: ...

    @overload
    def copy(
        self: AsyncClientProtocol,
        source: str,
        destination: str,
        destination_db: int | str | None = None,
        replace: bool = False,
    ) -> Awaitable[bool]: ...

    def copy(
        self,
        source: str,
        destination: str,
        destination_db: int | str | None = None,
        replace: bool = False,
    ) -> bool | Awaitable[bool]:
        """
        Copy the value stored in the ``source`` key to the ``destination`` key.

        ``destination_db`` an alternative destination database. By default,
        the ``destination`` key is created in the source Valkey database.

        ``replace`` whether the ``destination`` key should be removed before
        copying the value to it. By default, the value is not copied if
        the ``destination`` key already exists.

        For more information see https://valkey.io/commands/copy
        """
        params = [source, destination]
        if destination_db is not None:
            params.extend(["DB", destination_db])
        if replace:
            params.append("REPLACE")
        return self.execute_command("COPY", *params)

    @overload
    def decrby(self: SyncClientProtocol, name: KeyT, amount: int = 1) -> int: ...

    @overload
    def decrby(
        self: AsyncClientProtocol, name: KeyT, amount: int = 1
    ) -> Awaitable[int]: ...

    def decrby(self, name: KeyT, amount: int = 1) -> int | Awaitable[int]:
        """
        Decrements the value of ``key`` by ``amount``.  If no key exists,
        the value will be initialized as 0 - ``amount``

        For more information see https://valkey.io/commands/decrby
        """
        return self.execute_command("DECRBY", name, amount)

    decr = decrby

    @overload
    def delete(self: SyncClientProtocol, *names: KeyT) -> int: ...

    @overload
    def delete(self: AsyncClientProtocol, *names: KeyT) -> Awaitable[int]: ...

    def delete(self, *names: KeyT) -> int | Awaitable[int]:
        """
        Delete one or more keys specified by ``names``
        """
        return self.execute_command("DEL", *names)

    def __delitem__(self, name: KeyT):
        self.delete(name)

    @overload
    def delex(
        self: SyncClientProtocol,
        name: KeyT,
        ifeq: EncodableT | None = None,
        ifne: EncodableT | None = None,
    ) -> bool: ...

    @overload
    def delex(
        self: AsyncClientProtocol,
        name: KeyT,
        ifeq: EncodableT | None = None,
        ifne: EncodableT | None = None,
    ) -> Awaitable[bool]: ...

    def delex(
        self,
        name: KeyT,
        ifeq: EncodableT | None = None,
        ifne: EncodableT | None = None,
    ) -> bool | Awaitable[bool]:
        """
        Delete the string key ``name`` if its value matches a condition, and
        return whether it was deleted.

        ``ifeq`` deletes the key only if its value equals ``ifeq``.

        ``ifne`` deletes the key only if its value is not ``ifne``.

        Exactly one of ``ifeq`` and ``ifne`` is required.

        For more information see https://valkey.io/commands/delex
        """
        if (ifeq is None) == (ifne is None):
            raise DataError("``delex`` requires exactly one of ``ifeq`` and ``ifne``.")
        if ifeq is not None:
            return self.execute_command("DELEX", name, "IFEQ", ifeq)
        return self.execute_command("DELEX", name, "IFNE", ifne)

    @overload
    def dump(self: SyncClientProtocol, name: KeyT) -> StringTypeT | None: ...

    @overload
    def dump(
        self: AsyncClientProtocol, name: KeyT
    ) -> Awaitable[StringTypeT | None]: ...

    def dump(self, name: KeyT) -> StringTypeT | None | Awaitable[StringTypeT | None]:
        """
        Return a serialized version of the value stored at the specified key.
        If key does not exist a nil bulk reply is returned.

        For more information see https://valkey.io/commands/dump
        """
        from valkey.client import NEVER_DECODE

        options = {}
        options[NEVER_DECODE] = []
        return self.execute_command("DUMP", name, **options)

    @overload
    def exists(self: SyncClientProtocol, *names: KeyT) -> int: ...

    @overload
    def exists(self: AsyncClientProtocol, *names: KeyT) -> Awaitable[int]: ...

    def exists(self, *names: KeyT) -> int | Awaitable[int]:
        """
        Returns the number of ``names`` that exist

        For more information see https://valkey.io/commands/exists
        """
        return self.execute_command("EXISTS", *names, keys=names)

    __contains__ = exists

    @overload
    def expire(
        self: SyncClientProtocol,
        name: KeyT,
        time: ExpiryT,
        nx: bool = False,
        xx: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> bool: ...

    @overload
    def expire(
        self: AsyncClientProtocol,
        name: KeyT,
        time: ExpiryT,
        nx: bool = False,
        xx: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> Awaitable[bool]: ...

    def expire(
        self,
        name: KeyT,
        time: ExpiryT,
        nx: bool = False,
        xx: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> bool | Awaitable[bool]:
        """
        Set an expire flag on key ``name`` for ``time`` seconds with given
        ``option``. ``time`` can be represented by an integer or a Python timedelta
        object.

        Valid options are:
            NX -> Set expiry only when the key has no expiry
            XX -> Set expiry only when the key has an existing expiry
            GT -> Set expiry only when the new expiry is greater than current one
            LT -> Set expiry only when the new expiry is less than current one

        For more information see https://valkey.io/commands/expire
        """
        if isinstance(time, datetime.timedelta):
            time = int(time.total_seconds())

        exp_option = list()
        if nx:
            exp_option.append("NX")
        if xx:
            exp_option.append("XX")
        if gt:
            exp_option.append("GT")
        if lt:
            exp_option.append("LT")

        return self.execute_command("EXPIRE", name, time, *exp_option)

    @overload
    def expireat(
        self: SyncClientProtocol,
        name: KeyT,
        when: AbsExpiryT,
        nx: bool = False,
        xx: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> bool: ...

    @overload
    def expireat(
        self: AsyncClientProtocol,
        name: KeyT,
        when: AbsExpiryT,
        nx: bool = False,
        xx: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> Awaitable[bool]: ...

    def expireat(
        self,
        name: KeyT,
        when: AbsExpiryT,
        nx: bool = False,
        xx: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> bool | Awaitable[bool]:
        """
        Set an expire flag on key ``name`` with given ``option``. ``when``
        can be represented as an integer indicating unix time or a Python
        datetime object.

        Valid options are:
            -> NX -- Set expiry only when the key has no expiry
            -> XX -- Set expiry only when the key has an existing expiry
            -> GT -- Set expiry only when the new expiry is greater than current one
            -> LT -- Set expiry only when the new expiry is less than current one

        For more information see https://valkey.io/commands/expireat
        """
        if isinstance(when, datetime.datetime):
            when = int(when.timestamp())

        exp_option = list()
        if nx:
            exp_option.append("NX")
        if xx:
            exp_option.append("XX")
        if gt:
            exp_option.append("GT")
        if lt:
            exp_option.append("LT")

        return self.execute_command("EXPIREAT", name, when, *exp_option)

    @overload
    def expiretime(self: SyncClientProtocol, key: str) -> int: ...

    @overload
    def expiretime(self: AsyncClientProtocol, key: str) -> Awaitable[int]: ...

    def expiretime(self, key: str) -> int | Awaitable[int]:
        """
        Returns the absolute Unix timestamp (since January 1, 1970) in seconds
        at which the given key will expire.

        For more information see https://valkey.io/commands/expiretime
        """
        return self.execute_command("EXPIRETIME", key)

    @overload
    def get(self: SyncClientProtocol, name: KeyT) -> StringTypeT | None: ...

    @overload
    def get(self: AsyncClientProtocol, name: KeyT) -> Awaitable[StringTypeT | None]: ...

    def get(self, name: KeyT) -> StringTypeT | None | Awaitable[StringTypeT | None]:
        """
        Return the value at key ``name``, or None if the key doesn't exist

        For more information see https://valkey.io/commands/get
        """
        return self.execute_command("GET", name, keys=[name])

    @overload
    def getdel(self: SyncClientProtocol, name: KeyT) -> StringTypeT | None: ...

    @overload
    def getdel(
        self: AsyncClientProtocol, name: KeyT
    ) -> Awaitable[StringTypeT | None]: ...

    def getdel(self, name: KeyT) -> StringTypeT | None | Awaitable[StringTypeT | None]:
        """
        Get the value at key ``name`` and delete the key. This command
        is similar to GET, except for the fact that it also deletes
        the key on success (if and only if the key's value type
        is a string).

        For more information see https://valkey.io/commands/getdel
        """
        return self.execute_command("GETDEL", name)

    @overload
    def getex(
        self: SyncClientProtocol,
        name: KeyT,
        ex: ExpiryT | None = None,
        px: ExpiryT | None = None,
        exat: AbsExpiryT | None = None,
        pxat: AbsExpiryT | None = None,
        persist: bool = False,
    ) -> StringTypeT | None: ...

    @overload
    def getex(
        self: AsyncClientProtocol,
        name: KeyT,
        ex: ExpiryT | None = None,
        px: ExpiryT | None = None,
        exat: AbsExpiryT | None = None,
        pxat: AbsExpiryT | None = None,
        persist: bool = False,
    ) -> Awaitable[StringTypeT | None]: ...

    def getex(
        self,
        name: KeyT,
        ex: ExpiryT | None = None,
        px: ExpiryT | None = None,
        exat: AbsExpiryT | None = None,
        pxat: AbsExpiryT | None = None,
        persist: bool = False,
    ) -> StringTypeT | None | Awaitable[StringTypeT | None]:
        """
        Get the value of key and optionally set its expiration.
        GETEX is similar to GET, but is a write command with
        additional options. All time parameters can be given as
        datetime.timedelta or integers.

        ``ex`` sets an expire flag on key ``name`` for ``ex`` seconds.

        ``px`` sets an expire flag on key ``name`` for ``px`` milliseconds.

        ``exat`` sets an expire flag on key ``name`` for ``ex`` seconds,
        specified in unix time.

        ``pxat`` sets an expire flag on key ``name`` for ``ex`` milliseconds,
        specified in unix time.

        ``persist`` remove the time to live associated with ``name``.

        For more information see https://valkey.io/commands/getex
        """

        opvs = sum(op is not None for op in [ex, px, exat, pxat])
        if opvs > 1 or (opvs and persist):
            raise DataError(
                "``ex``, ``px``, ``exat``, ``pxat``, "
                "and ``persist`` are mutually exclusive."
            )

        pieces: list[EncodableT] = []
        # similar to set command
        if ex is not None:
            pieces.append("EX")
            if isinstance(ex, datetime.timedelta):
                ex = int(ex.total_seconds())
            pieces.append(ex)
        if px is not None:
            pieces.append("PX")
            if isinstance(px, datetime.timedelta):
                px = int(px.total_seconds() * 1000)
            pieces.append(px)
        # similar to pexpireat command
        if exat is not None:
            pieces.append("EXAT")
            if isinstance(exat, datetime.datetime):
                exat = int(exat.timestamp())
            pieces.append(exat)
        if pxat is not None:
            pieces.append("PXAT")
            if isinstance(pxat, datetime.datetime):
                pxat = int(pxat.timestamp() * 1000)
            pieces.append(pxat)
        if persist:
            pieces.append("PERSIST")

        return self.execute_command("GETEX", name, *pieces)

    def __getitem__(self, name: KeyT):
        """
        Return the value at key ``name``, raises a KeyError if the key
        doesn't exist.
        """
        value = self.get(name)
        if value is not None:
            return value
        raise KeyError(name)

    @overload
    def getbit(self: SyncClientProtocol, name: KeyT, offset: int) -> int: ...

    @overload
    def getbit(
        self: AsyncClientProtocol, name: KeyT, offset: int
    ) -> Awaitable[int]: ...

    def getbit(self, name: KeyT, offset: int) -> int | Awaitable[int]:
        """
        Returns an integer indicating the value of ``offset`` in ``name``

        For more information see https://valkey.io/commands/getbit
        """
        return self.execute_command("GETBIT", name, offset, keys=[name])

    @overload
    def getrange(
        self: SyncClientProtocol, key: KeyT, start: int, end: int
    ) -> StringTypeT: ...

    @overload
    def getrange(
        self: AsyncClientProtocol, key: KeyT, start: int, end: int
    ) -> Awaitable[StringTypeT]: ...

    def getrange(
        self, key: KeyT, start: int, end: int
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Returns the substring of the string value stored at ``key``,
        determined by the offsets ``start`` and ``end`` (both are inclusive)

        For more information see https://valkey.io/commands/getrange
        """
        return self.execute_command("GETRANGE", key, start, end, keys=[key])

    @overload
    def getset(
        self: SyncClientProtocol, name: KeyT, value: EncodableT
    ) -> StringTypeT | None: ...

    @overload
    def getset(
        self: AsyncClientProtocol, name: KeyT, value: EncodableT
    ) -> Awaitable[StringTypeT | None]: ...

    def getset(
        self, name: KeyT, value: EncodableT
    ) -> StringTypeT | None | Awaitable[StringTypeT | None]:
        """
        Sets the value at key ``name`` to ``value``
        and returns the old value at key ``name`` atomically.

        As per Valkey 6.2, GETSET is considered deprecated.
        Please use SET with GET parameter in new code.

        For more information see https://valkey.io/commands/getset
        """
        return self.execute_command("GETSET", name, value)

    @overload
    def incrby(self: SyncClientProtocol, name: KeyT, amount: int = 1) -> int: ...

    @overload
    def incrby(
        self: AsyncClientProtocol, name: KeyT, amount: int = 1
    ) -> Awaitable[int]: ...

    def incrby(self, name: KeyT, amount: int = 1) -> int | Awaitable[int]:
        """
        Increments the value of ``key`` by ``amount``.  If no key exists,
        the value will be initialized as ``amount``

        For more information see https://valkey.io/commands/incrby
        """
        return self.execute_command("INCRBY", name, amount)

    incr = incrby

    @overload
    def incrbyfloat(
        self: SyncClientProtocol, name: KeyT, amount: float = 1.0
    ) -> float: ...

    @overload
    def incrbyfloat(
        self: AsyncClientProtocol, name: KeyT, amount: float = 1.0
    ) -> Awaitable[float]: ...

    def incrbyfloat(self, name: KeyT, amount: float = 1.0) -> float | Awaitable[float]:
        """
        Increments the value at key ``name`` by floating ``amount``.
        If no key exists, the value will be initialized as ``amount``

        For more information see https://valkey.io/commands/incrbyfloat
        """
        return self.execute_command("INCRBYFLOAT", name, amount)

    @overload
    def keys(
        self: SyncClientProtocol, pattern: PatternT = "*", **kwargs
    ) -> list[StringTypeT]: ...

    @overload
    def keys(
        self: AsyncClientProtocol, pattern: PatternT = "*", **kwargs
    ) -> Awaitable[list[StringTypeT]]: ...

    def keys(
        self, pattern: PatternT = "*", **kwargs
    ) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """
        Returns a list of keys matching ``pattern``

        For more information see https://valkey.io/commands/keys
        """
        return self.execute_command("KEYS", pattern, **kwargs)

    @overload
    def lmove(
        self: SyncClientProtocol,
        first_list: str,
        second_list: str,
        src: str = "LEFT",
        dest: str = "RIGHT",
    ) -> StringTypeT | None: ...

    @overload
    def lmove(
        self: AsyncClientProtocol,
        first_list: str,
        second_list: str,
        src: str = "LEFT",
        dest: str = "RIGHT",
    ) -> Awaitable[StringTypeT | None]: ...

    def lmove(
        self,
        first_list: str,
        second_list: str,
        src: str = "LEFT",
        dest: str = "RIGHT",
    ) -> StringTypeT | None | Awaitable[StringTypeT | None]:
        """
        Atomically returns and removes the first/last element of a list,
        pushing it as the first/last element on the destination list.
        Returns the element being popped and pushed.

        For more information see https://valkey.io/commands/lmove
        """
        params = [first_list, second_list, src, dest]
        return self.execute_command("LMOVE", *params)

    @overload
    def blmove(
        self: SyncClientProtocol,
        first_list: str,
        second_list: str,
        timeout: int,
        src: str = "LEFT",
        dest: str = "RIGHT",
    ) -> StringTypeT | None: ...

    @overload
    def blmove(
        self: AsyncClientProtocol,
        first_list: str,
        second_list: str,
        timeout: int,
        src: str = "LEFT",
        dest: str = "RIGHT",
    ) -> Awaitable[StringTypeT | None]: ...

    def blmove(
        self,
        first_list: str,
        second_list: str,
        timeout: int,
        src: str = "LEFT",
        dest: str = "RIGHT",
    ) -> StringTypeT | None | Awaitable[StringTypeT | None]:
        """
        Blocking version of lmove.

        For more information see https://valkey.io/commands/blmove
        """
        params = [first_list, second_list, src, dest, timeout]
        return self.execute_command("BLMOVE", *params)

    @overload
    def mget(
        self: SyncClientProtocol, keys: KeysT, *args: EncodableT
    ) -> list[StringTypeT | None]: ...

    @overload
    def mget(
        self: AsyncClientProtocol, keys: KeysT, *args: EncodableT
    ) -> Awaitable[list[StringTypeT | None]]: ...

    def mget(
        self, keys: KeysT, *args: EncodableT
    ) -> list[StringTypeT | None] | Awaitable[list[StringTypeT | None]]:
        """
        Returns a list of values ordered identically to ``keys``

        For more information see https://valkey.io/commands/mget
        """
        from valkey.client import EMPTY_RESPONSE

        args = list_or_args(keys, args)
        options = {}
        if not args:
            options[EMPTY_RESPONSE] = []
        options["keys"] = args
        return self.execute_command("MGET", *args, **options)

    @overload
    def mset(
        self: SyncClientProtocol, mapping: Mapping[AnyKeyT, EncodableT]
    ) -> Literal[True]: ...

    @overload
    def mset(
        self: AsyncClientProtocol, mapping: Mapping[AnyKeyT, EncodableT]
    ) -> Awaitable[Literal[True]]: ...

    def mset(
        self, mapping: Mapping[AnyKeyT, EncodableT]
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Sets key/values based on a mapping. Mapping is a dictionary of
        key/value pairs. Both keys and values should be strings or types that
        can be cast to a string via str().

        For more information see https://valkey.io/commands/mset
        """
        items = []
        for pair in mapping.items():
            items.extend(pair)
        return self.execute_command("MSET", *items)

    @overload
    def msetnx(
        self: SyncClientProtocol, mapping: Mapping[AnyKeyT, EncodableT]
    ) -> bool: ...

    @overload
    def msetnx(
        self: AsyncClientProtocol, mapping: Mapping[AnyKeyT, EncodableT]
    ) -> Awaitable[bool]: ...

    def msetnx(self, mapping: Mapping[AnyKeyT, EncodableT]) -> bool | Awaitable[bool]:
        """
        Sets key/values based on a mapping if none of the keys are already set.
        Mapping is a dictionary of key/value pairs. Both keys and values
        should be strings or types that can be cast to a string via str().
        Returns a boolean indicating if the operation was successful.

        For more information see https://valkey.io/commands/msetnx
        """
        items = []
        for pair in mapping.items():
            items.extend(pair)
        return self.execute_command("MSETNX", *items)

    @overload
    def move(self: SyncClientProtocol, name: KeyT, db: str | int) -> bool: ...

    @overload
    def move(
        self: AsyncClientProtocol, name: KeyT, db: str | int
    ) -> Awaitable[bool]: ...

    def move(self, name: KeyT, db: str | int) -> bool | Awaitable[bool]:
        """
        Moves the key ``name`` to a different Valkey database ``db``

        For more information see https://valkey.io/commands/move
        """
        return self.execute_command("MOVE", name, db)

    @overload
    def persist(self: SyncClientProtocol, name: KeyT) -> bool: ...

    @overload
    def persist(self: AsyncClientProtocol, name: KeyT) -> Awaitable[bool]: ...

    def persist(self, name: KeyT) -> bool | Awaitable[bool]:
        """
        Removes an expiration on ``name``

        For more information see https://valkey.io/commands/persist
        """
        return self.execute_command("PERSIST", name)

    @overload
    def pexpire(
        self: SyncClientProtocol,
        name: KeyT,
        time: ExpiryT,
        nx: bool = False,
        xx: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> bool: ...

    @overload
    def pexpire(
        self: AsyncClientProtocol,
        name: KeyT,
        time: ExpiryT,
        nx: bool = False,
        xx: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> Awaitable[bool]: ...

    def pexpire(
        self,
        name: KeyT,
        time: ExpiryT,
        nx: bool = False,
        xx: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> bool | Awaitable[bool]:
        """
        Set an expire flag on key ``name`` for ``time`` milliseconds
        with given ``option``. ``time`` can be represented by an
        integer or a Python timedelta object.

        Valid options are:
            NX -> Set expiry only when the key has no expiry
            XX -> Set expiry only when the key has an existing expiry
            GT -> Set expiry only when the new expiry is greater than current one
            LT -> Set expiry only when the new expiry is less than current one

        For more information see https://valkey.io/commands/pexpire
        """
        if isinstance(time, datetime.timedelta):
            time = int(time.total_seconds() * 1000)

        exp_option = list()
        if nx:
            exp_option.append("NX")
        if xx:
            exp_option.append("XX")
        if gt:
            exp_option.append("GT")
        if lt:
            exp_option.append("LT")
        return self.execute_command("PEXPIRE", name, time, *exp_option)

    @overload
    def pexpireat(
        self: SyncClientProtocol,
        name: KeyT,
        when: AbsExpiryT,
        nx: bool = False,
        xx: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> bool: ...

    @overload
    def pexpireat(
        self: AsyncClientProtocol,
        name: KeyT,
        when: AbsExpiryT,
        nx: bool = False,
        xx: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> Awaitable[bool]: ...

    def pexpireat(
        self,
        name: KeyT,
        when: AbsExpiryT,
        nx: bool = False,
        xx: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> bool | Awaitable[bool]:
        """
        Set an expire flag on key ``name`` with given ``option``. ``when``
        can be represented as an integer representing unix time in
        milliseconds (unix time * 1000) or a Python datetime object.

        Valid options are:
            NX -> Set expiry only when the key has no expiry
            XX -> Set expiry only when the key has an existing expiry
            GT -> Set expiry only when the new expiry is greater than current one
            LT -> Set expiry only when the new expiry is less than current one

        For more information see https://valkey.io/commands/pexpireat
        """
        if isinstance(when, datetime.datetime):
            when = int(when.timestamp() * 1000)
        exp_option = list()
        if nx:
            exp_option.append("NX")
        if xx:
            exp_option.append("XX")
        if gt:
            exp_option.append("GT")
        if lt:
            exp_option.append("LT")
        return self.execute_command("PEXPIREAT", name, when, *exp_option)

    @overload
    def pexpiretime(self: SyncClientProtocol, key: str) -> int: ...

    @overload
    def pexpiretime(self: AsyncClientProtocol, key: str) -> Awaitable[int]: ...

    def pexpiretime(self, key: str) -> int | Awaitable[int]:
        """
        Returns the absolute Unix timestamp (since January 1, 1970) in milliseconds
        at which the given key will expire.

        For more information see https://valkey.io/commands/pexpiretime
        """
        return self.execute_command("PEXPIRETIME", key)

    @overload
    def psetex(
        self: SyncClientProtocol, name: KeyT, time_ms: ExpiryT, value: EncodableT
    ) -> Literal[True]: ...

    @overload
    def psetex(
        self: AsyncClientProtocol, name: KeyT, time_ms: ExpiryT, value: EncodableT
    ) -> Awaitable[Literal[True]]: ...

    def psetex(
        self, name: KeyT, time_ms: ExpiryT, value: EncodableT
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Set the value of key ``name`` to ``value`` that expires in ``time_ms``
        milliseconds. ``time_ms`` can be represented by an integer or a Python
        timedelta object

        For more information see https://valkey.io/commands/psetex
        """
        if isinstance(time_ms, datetime.timedelta):
            time_ms = int(time_ms.total_seconds() * 1000)
        return self.execute_command("PSETEX", name, time_ms, value)

    @overload
    def pttl(self: SyncClientProtocol, name: KeyT) -> int: ...

    @overload
    def pttl(self: AsyncClientProtocol, name: KeyT) -> Awaitable[int]: ...

    def pttl(self, name: KeyT) -> int | Awaitable[int]:
        """
        Returns the number of milliseconds until the key ``name`` will expire

        For more information see https://valkey.io/commands/pttl
        """
        return self.execute_command("PTTL", name)

    @overload
    def hrandfield(
        self: SyncClientProtocol,
        key: str,
        count: None = None,
        withvalues: Literal[False] = False,
    ) -> StringTypeT | None: ...

    @overload
    def hrandfield(
        self: SyncClientProtocol,
        key: str,
        count: int,
        withvalues: bool = False,
    ) -> list[StringTypeT]: ...

    @overload
    def hrandfield(
        self: AsyncClientProtocol,
        key: str,
        count: None = None,
        withvalues: Literal[False] = False,
    ) -> Awaitable[StringTypeT | None]: ...

    @overload
    def hrandfield(
        self: AsyncClientProtocol,
        key: str,
        count: int,
        withvalues: bool = False,
    ) -> Awaitable[list[StringTypeT]]: ...

    def hrandfield(
        self, key: str, count: int | None = None, withvalues: bool = False
    ) -> (
        StringTypeT
        | None
        | list[StringTypeT]
        | Awaitable[StringTypeT | None]
        | Awaitable[list[StringTypeT]]
    ):
        """
        Return a random field from the hash value stored at key.

        count: if the argument is positive, return an array of distinct fields.
        If called with a negative count, the behavior changes and the command
        is allowed to return the same field multiple times. In this case,
        the number of returned fields is the absolute value of the
        specified count.
        withvalues: The optional WITHVALUES modifier changes the reply so it
        includes the respective values of the randomly selected hash fields.

        For more information see https://valkey.io/commands/hrandfield
        """
        params = []
        if count is not None:
            params.append(count)
        if withvalues:
            params.append("WITHVALUES")

        return self.execute_command("HRANDFIELD", key, *params)

    @overload
    def randomkey(self: SyncClientProtocol, **kwargs) -> StringTypeT | None: ...

    @overload
    def randomkey(
        self: AsyncClientProtocol, **kwargs
    ) -> Awaitable[StringTypeT | None]: ...

    def randomkey(self, **kwargs) -> StringTypeT | None | Awaitable[StringTypeT | None]:
        """
        Returns the name of a random key

        For more information see https://valkey.io/commands/randomkey
        """
        return self.execute_command("RANDOMKEY", **kwargs)

    @overload
    def rename(self: SyncClientProtocol, src: KeyT, dst: KeyT) -> Literal[True]: ...

    @overload
    def rename(
        self: AsyncClientProtocol, src: KeyT, dst: KeyT
    ) -> Awaitable[Literal[True]]: ...

    def rename(self, src: KeyT, dst: KeyT) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Rename key ``src`` to ``dst``

        For more information see https://valkey.io/commands/rename
        """
        return self.execute_command("RENAME", src, dst)

    @overload
    def renamenx(self: SyncClientProtocol, src: KeyT, dst: KeyT) -> bool: ...

    @overload
    def renamenx(
        self: AsyncClientProtocol, src: KeyT, dst: KeyT
    ) -> Awaitable[bool]: ...

    def renamenx(self, src: KeyT, dst: KeyT) -> bool | Awaitable[bool]:
        """
        Rename key ``src`` to ``dst`` if ``dst`` doesn't already exist

        For more information see https://valkey.io/commands/renamenx
        """
        return self.execute_command("RENAMENX", src, dst)

    @overload
    def restore(
        self: SyncClientProtocol,
        name: KeyT,
        ttl: float,
        value: EncodableT,
        replace: bool = False,
        absttl: bool = False,
        idletime: int | None = None,
        frequency: int | None = None,
    ) -> StringTypeT: ...

    @overload
    def restore(
        self: AsyncClientProtocol,
        name: KeyT,
        ttl: float,
        value: EncodableT,
        replace: bool = False,
        absttl: bool = False,
        idletime: int | None = None,
        frequency: int | None = None,
    ) -> Awaitable[StringTypeT]: ...

    def restore(
        self,
        name: KeyT,
        ttl: float,
        value: EncodableT,
        replace: bool = False,
        absttl: bool = False,
        idletime: int | None = None,
        frequency: int | None = None,
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Create a key using the provided serialized value, previously obtained
        using DUMP.

        ``replace`` allows an existing key on ``name`` to be overridden. If
        it's not specified an error is raised on collision.

        ``absttl`` if True, specified ``ttl`` should represent an absolute Unix
        timestamp in milliseconds in which the key will expire.

        ``idletime`` Used for eviction, this is the number of seconds the
        key must be idle, prior to execution.

        ``frequency`` Used for eviction, this is the frequency counter of
        the object stored at the key, prior to execution.

        For more information see https://valkey.io/commands/restore
        """
        params = [name, ttl, value]
        if replace:
            params.append("REPLACE")
        if absttl:
            params.append("ABSTTL")
        if idletime is not None:
            params.append("IDLETIME")
            try:
                params.append(int(idletime))
            except ValueError:
                raise DataError("idletime must be an integer")

        if frequency is not None:
            params.append("FREQ")
            try:
                params.append(int(frequency))
            except ValueError:
                raise DataError("frequency must be an integer")

        return self.execute_command("RESTORE", *params)

    @overload
    def set(
        self: SyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        ex: ExpiryT | None = None,
        px: ExpiryT | None = None,
        nx: bool = False,
        xx: bool = False,
        keepttl: bool = False,
        get: bool = False,
        exat: AbsExpiryT | None = None,
        pxat: AbsExpiryT | None = None,
        ifeq: EncodableT | None = None,
        ifne: EncodableT | None = None,
    ) -> bool | StringTypeT | None: ...

    @overload
    def set(
        self: AsyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        ex: ExpiryT | None = None,
        px: ExpiryT | None = None,
        nx: bool = False,
        xx: bool = False,
        keepttl: bool = False,
        get: bool = False,
        exat: AbsExpiryT | None = None,
        pxat: AbsExpiryT | None = None,
        ifeq: EncodableT | None = None,
        ifne: EncodableT | None = None,
    ) -> Awaitable[bool | StringTypeT | None]: ...

    def set(
        self,
        name: KeyT,
        value: EncodableT,
        ex: ExpiryT | None = None,
        px: ExpiryT | None = None,
        nx: bool = False,
        xx: bool = False,
        keepttl: bool = False,
        get: bool = False,
        exat: AbsExpiryT | None = None,
        pxat: AbsExpiryT | None = None,
        ifeq: EncodableT | None = None,
        ifne: EncodableT | None = None,
    ) -> bool | StringTypeT | None | Awaitable[bool | StringTypeT | None]:
        """
        Set the value at key ``name`` to ``value``

        ``ex`` sets an expire flag on key ``name`` for ``ex`` seconds.

        ``px`` sets an expire flag on key ``name`` for ``px`` milliseconds.

        ``nx`` if set to True, set the value at key ``name`` to ``value`` only
            if it does not exist.

        ``xx`` if set to True, set the value at key ``name`` to ``value`` only
            if it already exists.

        ``keepttl`` if True, retain the time to live associated with the key.

        ``get`` if True, set the value at key ``name`` to ``value`` and return
            the old value stored at key, or None if the key did not exist.

        ``exat`` sets an expire flag on key ``name`` for ``ex`` seconds,
            specified in unix time.

        ``pxat`` sets an expire flag on key ``name`` for ``ex`` milliseconds,
            specified in unix time.

        ``ifeq`` if given, set the value at key ``name`` only if its current
            value equals ``ifeq``.

        ``ifne`` if given, set the value at key ``name`` only if its current
            value is not ``ifne``, or the key does not exist.

        ``nx``, ``xx``, ``ifeq`` and ``ifne`` are mutually exclusive. When the
        condition isn't met, the value isn't set and None is returned, or the
        old value if ``get`` is True.

        For more information see https://valkey.io/commands/set
        """
        params = sum(op is not None for op in [ex, px, exat, pxat])
        if params > 1:
            raise DataError(
                "``ex``, ``px``, ``exat`` and ``pxat`` are mutually exclusive."
            )
        conditions = sum([bool(nx), bool(xx), ifeq is not None, ifne is not None])
        if conditions > 1:
            raise DataError(
                "``nx``, ``xx``, ``ifeq`` and ``ifne`` are mutually exclusive."
            )
        pieces: list[EncodableT] = [name, value]
        options = {}
        if ex is not None:
            pieces.append("EX")
            if isinstance(ex, datetime.timedelta):
                pieces.append(int(ex.total_seconds()))
            elif isinstance(ex, int):
                pieces.append(ex)
            elif isinstance(ex, str) and ex.isdigit():
                pieces.append(int(ex))
            else:
                raise DataError("ex must be datetime.timedelta or int")
        if px is not None:
            pieces.append("PX")
            if isinstance(px, datetime.timedelta):
                pieces.append(int(px.total_seconds() * 1000))
            elif isinstance(px, int):
                pieces.append(px)
            else:
                raise DataError("px must be datetime.timedelta or int")
        if exat is not None:
            pieces.append("EXAT")
            if isinstance(exat, datetime.datetime):
                exat = int(exat.timestamp())
            pieces.append(exat)
        if pxat is not None:
            pieces.append("PXAT")
            if isinstance(pxat, datetime.datetime):
                pxat = int(pxat.timestamp() * 1000)
            pieces.append(pxat)
        if keepttl:
            pieces.append("KEEPTTL")

        if nx:
            pieces.append("NX")
        if xx:
            pieces.append("XX")
        if ifeq is not None:
            pieces.extend(["IFEQ", ifeq])
        if ifne is not None:
            pieces.extend(["IFNE", ifne])

        if get:
            pieces.append("GET")
            options["get"] = True

        return self.execute_command("SET", *pieces, **options)

    def __setitem__(self, name: KeyT, value: EncodableT):
        self.set(name, value)

    @overload
    def setbit(
        self: SyncClientProtocol, name: KeyT, offset: int, value: int
    ) -> int: ...

    @overload
    def setbit(
        self: AsyncClientProtocol, name: KeyT, offset: int, value: int
    ) -> Awaitable[int]: ...

    def setbit(self, name: KeyT, offset: int, value: int) -> int | Awaitable[int]:
        """
        Flag the ``offset`` in ``name`` as ``value``. Returns an integer
        indicating the previous value of ``offset``.

        For more information see https://valkey.io/commands/setbit
        """
        value = value and 1 or 0
        return self.execute_command("SETBIT", name, offset, value)

    @overload
    def setex(
        self: SyncClientProtocol, name: KeyT, time: ExpiryT, value: EncodableT
    ) -> Literal[True]: ...

    @overload
    def setex(
        self: AsyncClientProtocol, name: KeyT, time: ExpiryT, value: EncodableT
    ) -> Awaitable[Literal[True]]: ...

    def setex(
        self, name: KeyT, time: ExpiryT, value: EncodableT
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Set the value of key ``name`` to ``value`` that expires in ``time``
        seconds. ``time`` can be represented by an integer or a Python
        timedelta object.

        For more information see https://valkey.io/commands/setex
        """
        if isinstance(time, datetime.timedelta):
            time = int(time.total_seconds())
        return self.execute_command("SETEX", name, time, value)

    @overload
    def setnx(self: SyncClientProtocol, name: KeyT, value: EncodableT) -> bool: ...

    @overload
    def setnx(
        self: AsyncClientProtocol, name: KeyT, value: EncodableT
    ) -> Awaitable[bool]: ...

    def setnx(self, name: KeyT, value: EncodableT) -> bool | Awaitable[bool]:
        """
        Set the value of key ``name`` to ``value`` if key doesn't exist

        For more information see https://valkey.io/commands/setnx
        """
        return self.execute_command("SETNX", name, value)

    @overload
    def setrange(
        self: SyncClientProtocol, name: KeyT, offset: int, value: EncodableT
    ) -> int: ...

    @overload
    def setrange(
        self: AsyncClientProtocol, name: KeyT, offset: int, value: EncodableT
    ) -> Awaitable[int]: ...

    def setrange(
        self, name: KeyT, offset: int, value: EncodableT
    ) -> int | Awaitable[int]:
        """
        Overwrite bytes in the value of ``name`` starting at ``offset`` with
        ``value``. If ``offset`` plus the length of ``value`` exceeds the
        length of the original value, the new value will be larger than before.
        If ``offset`` exceeds the length of the original value, null bytes
        will be used to pad between the end of the previous value and the start
        of what's being injected.

        Returns the length of the new string.

        For more information see https://valkey.io/commands/setrange
        """
        return self.execute_command("SETRANGE", name, offset, value)

    # TODO: stralgo needs to be removed since it's missing in Valkey
    @overload
    def stralgo(
        self: SyncClientProtocol,
        algo: Literal["LCS"],
        value1: KeyT,
        value2: KeyT,
        specific_argument: Literal["strings", "keys"] = "strings",
        *,
        len: Literal[True],
        idx: Literal[False] = False,
        minmatchlen: int | None = None,
        withmatchlen: bool = False,
        **kwargs,
    ) -> int: ...

    @overload
    def stralgo(
        self: SyncClientProtocol,
        algo: Literal["LCS"],
        value1: KeyT,
        value2: KeyT,
        specific_argument: Literal["strings", "keys"] = "strings",
        *,
        len: Literal[False] = False,
        idx: Literal[True],
        minmatchlen: int | None = None,
        withmatchlen: bool = False,
        **kwargs,
    ) -> dict[StringTypeT, Any]: ...

    @overload
    def stralgo(
        self: SyncClientProtocol,
        algo: Literal["LCS"],
        value1: KeyT,
        value2: KeyT,
        specific_argument: Literal["strings", "keys"] = "strings",
        *,
        len: Literal[False] = False,
        idx: Literal[False] = False,
        minmatchlen: int | None = None,
        withmatchlen: bool = False,
        **kwargs,
    ) -> StringTypeT: ...

    @overload
    def stralgo(
        self: AsyncClientProtocol,
        algo: Literal["LCS"],
        value1: KeyT,
        value2: KeyT,
        specific_argument: Literal["strings", "keys"] = "strings",
        *,
        len: Literal[True],
        idx: Literal[False] = False,
        minmatchlen: int | None = None,
        withmatchlen: bool = False,
        **kwargs,
    ) -> Awaitable[int]: ...

    @overload
    def stralgo(
        self: AsyncClientProtocol,
        algo: Literal["LCS"],
        value1: KeyT,
        value2: KeyT,
        specific_argument: Literal["strings", "keys"] = "strings",
        *,
        len: Literal[False] = False,
        idx: Literal[True],
        minmatchlen: int | None = None,
        withmatchlen: bool = False,
        **kwargs,
    ) -> Awaitable[dict[StringTypeT, Any]]: ...

    @overload
    def stralgo(
        self: AsyncClientProtocol,
        algo: Literal["LCS"],
        value1: KeyT,
        value2: KeyT,
        specific_argument: Literal["strings", "keys"] = "strings",
        *,
        len: Literal[False] = False,
        idx: Literal[False] = False,
        minmatchlen: int | None = None,
        withmatchlen: bool = False,
        **kwargs,
    ) -> Awaitable[StringTypeT]: ...

    def stralgo(
        self,
        algo: Literal["LCS"],
        value1: KeyT,
        value2: KeyT,
        specific_argument: Literal["strings", "keys"] = "strings",
        len: bool = False,
        idx: bool = False,
        minmatchlen: int | None = None,
        withmatchlen: bool = False,
        **kwargs,
    ) -> (
        StringTypeT
        | int
        | dict[StringTypeT, Any]
        | Awaitable[StringTypeT]
        | Awaitable[int]
        | Awaitable[dict[StringTypeT, Any]]
    ):
        """
        Implements complex algorithms that operate on strings.
        Right now the only algorithm implemented is the LCS algorithm
        (longest common substring). However new algorithms could be
        implemented in the future.

        ``algo`` Right now must be LCS
        ``value1`` and ``value2`` Can be two strings or two keys
        ``specific_argument`` Specifying if the arguments to the algorithm
        will be keys or strings. strings is the default.
        ``len`` Returns just the len of the match.
        ``idx`` Returns the match positions in each string.
        ``minmatchlen`` Restrict the list of matches to the ones of a given
        minimal length. Can be provided only when ``idx`` set to True.
        ``withmatchlen`` Returns the matches with the len of the match.
        Can be provided only when ``idx`` set to True.

        For more information see https://valkey.io/commands/stralgo
        """
        # check validity
        supported_algo = ["LCS"]
        if algo not in supported_algo:
            supported_algos_str = ", ".join(supported_algo)
            raise DataError(f"The supported algorithms are: {supported_algos_str}")
        if specific_argument not in ["keys", "strings"]:
            raise DataError("specific_argument can be only keys or strings")
        if len and idx:
            raise DataError("len and idx cannot be provided together.")

        pieces: list[EncodableT] = [algo, specific_argument.upper(), value1, value2]
        if len:
            pieces.append(b"LEN")
        if idx:
            pieces.append(b"IDX")
        try:
            int(minmatchlen)
            pieces.extend([b"MINMATCHLEN", minmatchlen])
        except TypeError:
            pass
        if withmatchlen:
            pieces.append(b"WITHMATCHLEN")

        return self.execute_command(
            "STRALGO",
            *pieces,
            len=len,
            idx=idx,
            minmatchlen=minmatchlen,
            withmatchlen=withmatchlen,
            **kwargs,
        )

    @overload
    def strlen(self: SyncClientProtocol, name: KeyT) -> int: ...

    @overload
    def strlen(self: AsyncClientProtocol, name: KeyT) -> Awaitable[int]: ...

    def strlen(self, name: KeyT) -> int | Awaitable[int]:
        """
        Return the number of bytes stored in the value of ``name``

        For more information see https://valkey.io/commands/strlen
        """
        return self.execute_command("STRLEN", name, keys=[name])

    @overload
    def substr(
        self: SyncClientProtocol, name: KeyT, start: int, end: int = -1
    ) -> StringTypeT: ...

    @overload
    def substr(
        self: AsyncClientProtocol, name: KeyT, start: int, end: int = -1
    ) -> Awaitable[StringTypeT]: ...

    def substr(
        self, name: KeyT, start: int, end: int = -1
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Return a substring of the string at key ``name``. ``start`` and ``end``
        are 0-based integers specifying the portion of the string to return.
        """
        return self.execute_command("SUBSTR", name, start, end, keys=[name])

    @overload
    def touch(self: SyncClientProtocol, *args: KeyT) -> int: ...

    @overload
    def touch(self: AsyncClientProtocol, *args: KeyT) -> Awaitable[int]: ...

    def touch(self, *args: KeyT) -> int | Awaitable[int]:
        """
        Alters the last access time of a key(s) ``*args``. A key is ignored
        if it does not exist.

        For more information see https://valkey.io/commands/touch
        """
        return self.execute_command("TOUCH", *args)

    @overload
    def ttl(self: SyncClientProtocol, name: KeyT) -> int: ...

    @overload
    def ttl(self: AsyncClientProtocol, name: KeyT) -> Awaitable[int]: ...

    def ttl(self, name: KeyT) -> int | Awaitable[int]:
        """
        Returns the number of seconds until the key ``name`` will expire

        For more information see https://valkey.io/commands/ttl
        """
        return self.execute_command("TTL", name)

    @overload
    def type(self: SyncClientProtocol, name: KeyT) -> StringTypeT: ...

    @overload
    def type(self: AsyncClientProtocol, name: KeyT) -> Awaitable[StringTypeT]: ...

    def type(self, name: KeyT) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Returns the type of key ``name``

        For more information see https://valkey.io/commands/type
        """
        return self.execute_command("TYPE", name, keys=[name])

    def watch(self, *names: KeyT) -> None:
        """
        Watches the values at keys ``names``, or None if the key doesn't exist

        For more information see https://valkey.io/commands/watch
        """
        warnings.warn(DeprecationWarning("Call WATCH from a Pipeline object"))

    def unwatch(self) -> None:
        """
        Unwatches the value at key ``name``, or None of the key doesn't exist

        For more information see https://valkey.io/commands/unwatch
        """
        warnings.warn(DeprecationWarning("Call UNWATCH from a Pipeline object"))

    @overload
    def unlink(self: SyncClientProtocol, *names: KeyT) -> int: ...

    @overload
    def unlink(self: AsyncClientProtocol, *names: KeyT) -> Awaitable[int]: ...

    def unlink(self, *names: KeyT) -> int | Awaitable[int]:
        """
        Unlink one or more keys specified by ``names``

        For more information see https://valkey.io/commands/unlink
        """
        return self.execute_command("UNLINK", *names)

    @overload
    def lcs(
        self: SyncClientProtocol,
        key1: str,
        key2: str,
        *,
        len: Literal[True],
        idx: Literal[False] = False,
        minmatchlen: int = 0,
        withmatchlen: bool = False,
    ) -> int: ...

    @overload
    def lcs(
        self: SyncClientProtocol,
        key1: str,
        key2: str,
        *,
        len: Literal[False] = False,
        idx: Literal[True],
        minmatchlen: int = 0,
        withmatchlen: bool = False,
    ) -> LCSIdxData: ...

    @overload
    def lcs(
        self: SyncClientProtocol,
        key1: str,
        key2: str,
        *,
        len: Literal[False] = False,
        idx: Literal[False] = False,
        minmatchlen: int = 0,
        withmatchlen: bool = False,
    ) -> StringTypeT: ...

    @overload
    def lcs(
        self: AsyncClientProtocol,
        key1: str,
        key2: str,
        *,
        len: Literal[True],
        idx: Literal[False] = False,
        minmatchlen: int = 0,
        withmatchlen: bool = False,
    ) -> Awaitable[int]: ...

    @overload
    def lcs(
        self: AsyncClientProtocol,
        key1: str,
        key2: str,
        *,
        len: Literal[False] = False,
        idx: Literal[True],
        minmatchlen: int = 0,
        withmatchlen: bool = False,
    ) -> Awaitable[LCSIdxData]: ...

    @overload
    def lcs(
        self: AsyncClientProtocol,
        key1: str,
        key2: str,
        *,
        len: Literal[False] = False,
        idx: Literal[False] = False,
        minmatchlen: int = 0,
        withmatchlen: bool = False,
    ) -> Awaitable[StringTypeT]: ...

    def lcs(
        self,
        key1: str,
        key2: str,
        len: bool = False,
        idx: bool = False,
        minmatchlen: int = 0,
        withmatchlen: bool = False,
    ) -> (
        StringTypeT
        | int
        | LCSIdxData
        | Awaitable[StringTypeT]
        | Awaitable[int]
        | Awaitable[LCSIdxData]
    ):
        """
        Find the longest common subsequence between ``key1`` and ``key2``.
        If ``len`` is true the length of the match will be returned.
        If ``idx`` is true the match position in each strings will be returned.
        ``minmatchlen`` restrict the list of matches to the ones of
        the given ``minmatchlen``.
        If ``withmatchlen`` the length of the match also will be returned.
        For more information see https://valkey.io/commands/lcs
        """
        pieces = [key1, key2]
        if len:
            pieces.append("LEN")
        if idx:
            pieces.append("IDX")
        if minmatchlen != 0:
            pieces.extend(["MINMATCHLEN", minmatchlen])
        if withmatchlen:
            pieces.append("WITHMATCHLEN")
        return self.execute_command("LCS", *pieces, keys=[key1, key2])


class AsyncBasicKeyCommands(BasicKeyCommands):
    def __delitem__(self, name: KeyT):
        raise TypeError("Async Valkey client does not support class deletion")

    def __contains__(self, name: KeyT):
        raise TypeError("Async Valkey client does not support class inclusion")

    def __getitem__(self, name: KeyT):
        raise TypeError("Async Valkey client does not support class retrieval")

    def __setitem__(self, name: KeyT, value: EncodableT):
        raise TypeError("Async Valkey client does not support class assignment")

    async def watch(self, *names: KeyT) -> None:
        return super().watch(*names)

    async def unwatch(self) -> None:
        return super().unwatch()


class ListCommands(CommandsProtocol):
    """
    Valkey commands for List data type.
    see: https://valkey.io/topics/data-types#lists
    """

    # TODO: blpop and brpop could use a callback in RESP3
    @overload
    def blpop(
        self: SyncClientProtocol,
        keys: StringTypeT | Iterable[StringTypeT],
        timeout: Literal[0] = 0,
    ) -> BlockingPopResult: ...

    @overload
    def blpop(
        self: SyncClientProtocol,
        keys: StringTypeT | Iterable[StringTypeT],
        timeout: float,
    ) -> BlockingPopResult | None: ...

    @overload
    def blpop(
        self: AsyncClientProtocol,
        keys: StringTypeT | Iterable[StringTypeT],
        timeout: Literal[0] = 0,
    ) -> Awaitable[BlockingPopResult]: ...

    @overload
    def blpop(
        self: AsyncClientProtocol,
        keys: StringTypeT | Iterable[StringTypeT],
        timeout: float,
    ) -> Awaitable[BlockingPopResult | None]: ...

    def blpop(
        self,
        keys: StringTypeT | Iterable[StringTypeT],
        timeout: float = 0,
    ) -> BlockingPopResult | None | Awaitable[BlockingPopResult | None]:
        """
        LPOP a value off of the first non-empty list
        named in the ``keys`` list.

        If none of the lists in ``keys`` has a value to LPOP, then block
        for ``timeout`` seconds, or until a value gets pushed on to one
        of the lists.

        If timeout is 0, then block indefinitely.

        For more information see https://valkey.io/commands/blpop
        """
        # TODO: remove
        if timeout is None:
            timeout = 0
        keys = list_or_args(keys, None)
        keys.append(timeout)
        return self.execute_command("BLPOP", *keys)

    @overload
    def brpop(
        self: SyncClientProtocol,
        keys: StringTypeT | Iterable[StringTypeT],
        timeout: Literal[0] = 0,
    ) -> BlockingPopResult: ...

    @overload
    def brpop(
        self: SyncClientProtocol,
        keys: StringTypeT | Iterable[StringTypeT],
        timeout: float,
    ) -> BlockingPopResult | None: ...

    @overload
    def brpop(
        self: AsyncClientProtocol,
        keys: StringTypeT | Iterable[StringTypeT],
        timeout: Literal[0] = 0,
    ) -> Awaitable[BlockingPopResult]: ...

    @overload
    def brpop(
        self: AsyncClientProtocol,
        keys: StringTypeT | Iterable[StringTypeT],
        timeout: float,
    ) -> Awaitable[BlockingPopResult | None]: ...

    def brpop(
        self,
        keys: StringTypeT | Iterable[StringTypeT],
        timeout: float = 0,
    ) -> BlockingPopResult | None | Awaitable[BlockingPopResult | None]:
        """
        RPOP a value off of the first non-empty list
        named in the ``keys`` list.

        If none of the lists in ``keys`` has a value to RPOP, then block
        for ``timeout`` seconds, or until a value gets pushed on to one
        of the lists.

        If timeout is 0, then block indefinitely.

        For more information see https://valkey.io/commands/brpop
        """
        # TODO: remove
        if timeout is None:
            timeout = 0
        keys = list_or_args(keys, None)
        keys.append(timeout)
        return self.execute_command("BRPOP", *keys)

    @overload
    def brpoplpush(
        self: SyncClientProtocol,
        src: KeyT,
        dst: KeyT,
        timeout: Literal[0] = 0,
    ) -> StringTypeT: ...

    @overload
    def brpoplpush(
        self: SyncClientProtocol,
        src: KeyT,
        dst: KeyT,
        timeout: float,
    ) -> StringTypeT | None: ...

    @overload
    def brpoplpush(
        self: AsyncClientProtocol,
        src: KeyT,
        dst: KeyT,
        timeout: Literal[0] = 0,
    ) -> Awaitable[StringTypeT]: ...

    @overload
    def brpoplpush(
        self: AsyncClientProtocol,
        src: KeyT,
        dst: KeyT,
        timeout: float,
    ) -> Awaitable[StringTypeT | None]: ...

    def brpoplpush(
        self,
        src: KeyT,
        dst: KeyT,
        timeout: float = 0,
    ) -> StringTypeT | None | Awaitable[StringTypeT | None]:
        """
        Pop a value off the tail of ``src``, push it on the head of ``dst``
        and then return it.

        This command blocks until a value is in ``src`` or until ``timeout``
        seconds elapse, whichever is first. A ``timeout`` value of 0 blocks
        forever.

        For more information see https://valkey.io/commands/brpoplpush
        """
        # TODO: remove
        if timeout is None:
            timeout = 0
        return self.execute_command("BRPOPLPUSH", src, dst, timeout)

    @overload
    def blmpop(
        self: SyncClientProtocol,
        timeout: Literal[0],
        numkeys: int,
        *keys: KeyT,
        direction: Literal["LEFT", "RIGHT"],
        count: int = 1,
    ) -> list[StringTypeT | list[StringTypeT]]: ...

    @overload
    def blmpop(
        self: SyncClientProtocol,
        timeout: float,
        numkeys: int,
        *keys: KeyT,
        direction: Literal["LEFT", "RIGHT"],
        count: int = 1,
    ) -> list[StringTypeT | list[StringTypeT]] | None: ...

    @overload
    def blmpop(
        self: AsyncClientProtocol,
        timeout: Literal[0],
        numkeys: int,
        *keys: KeyT,
        direction: Literal["LEFT", "RIGHT"],
        count: int = 1,
    ) -> Awaitable[list[StringTypeT | list[StringTypeT]]]: ...

    @overload
    def blmpop(
        self: AsyncClientProtocol,
        timeout: float,
        numkeys: int,
        *keys: KeyT,
        direction: Literal["LEFT", "RIGHT"],
        count: int = 1,
    ) -> Awaitable[list[StringTypeT | list[StringTypeT]] | None]: ...

    def blmpop(
        self,
        timeout: float,
        numkeys: int,
        *keys: KeyT,
        direction: str,
        count: int = 1,
    ) -> (
        list[StringTypeT | list[StringTypeT]]
        | None
        | Awaitable[list[StringTypeT | list[StringTypeT]] | None]
    ):
        """
        Pop ``count`` values (default 1) from first non-empty in the list
        of provided key names.

        When all lists are empty this command blocks the connection until another
        client pushes to it or until the timeout, timeout of 0 blocks indefinitely

        For more information see https://valkey.io/commands/blmpop
        """
        args = [timeout, numkeys, *keys, direction, "COUNT", count]

        return self.execute_command("BLMPOP", *args)

    @overload
    def lmpop(
        self: SyncClientProtocol,
        numkeys: int,
        *keys: KeyT,
        direction: Literal["LEFT", "RIGHT"],
        count: int = 1,
    ) -> list[StringTypeT | list[StringTypeT]] | None: ...

    @overload
    def lmpop(
        self: AsyncClientProtocol,
        numkeys: int,
        *keys: KeyT,
        direction: Literal["LEFT", "RIGHT"],
        count: int = 1,
    ) -> Awaitable[list[StringTypeT | list[StringTypeT]] | None]: ...

    def lmpop(
        self,
        numkeys: int,
        *keys: KeyT,
        direction: Literal["LEFT", "RIGHT"],
        count: int = 1,
    ) -> (
        list[StringTypeT | list[StringTypeT]]
        | None
        | Awaitable[list[StringTypeT | list[StringTypeT]] | None]
    ):
        """
        Pop ``count`` values (default 1) first non-empty list key from the list
        of args provided key names.

        For more information see https://valkey.io/commands/lmpop
        """
        args = [numkeys] + list(keys) + [direction]
        if count != 1:
            args.extend(["COUNT", count])

        return self.execute_command("LMPOP", *args)

    @overload
    def lindex(
        self: SyncClientProtocol, name: KeyT, index: int
    ) -> StringTypeT | None: ...

    @overload
    def lindex(
        self: AsyncClientProtocol, name: KeyT, index: int
    ) -> Awaitable[StringTypeT | None]: ...

    def lindex(
        self, name: KeyT, index: int
    ) -> StringTypeT | None | Awaitable[StringTypeT | None]:
        """
        Return the item from list ``name`` at position ``index``

        Negative indexes are supported and will return an item at the
        end of the list

        For more information see https://valkey.io/commands/lindex
        """
        return self.execute_command("LINDEX", name, index, keys=[name])

    @overload
    def linsert(
        self: SyncClientProtocol,
        name: KeyT,
        where: Literal["BEFORE", "AFTER"],
        refvalue: EncodableT,
        value: EncodableT,
    ) -> int: ...

    @overload
    def linsert(
        self: AsyncClientProtocol,
        name: KeyT,
        where: Literal["BEFORE", "AFTER"],
        refvalue: EncodableT,
        value: EncodableT,
    ) -> Awaitable[int]: ...

    def linsert(
        self,
        name: KeyT,
        where: str,
        refvalue: EncodableT,
        value: EncodableT,
    ) -> int | Awaitable[int]:
        """
        Insert ``value`` in list ``name`` either immediately before or after
        [``where``] ``refvalue``

        Returns the new length of the list on success or -1 if ``refvalue``
        is not in the list.

        For more information see https://valkey.io/commands/linsert
        """
        return self.execute_command("LINSERT", name, where, refvalue, value)

    @overload
    def llen(self: SyncClientProtocol, name: KeyT) -> int: ...

    @overload
    def llen(self: AsyncClientProtocol, name: KeyT) -> Awaitable[int]: ...

    def llen(self, name: KeyT) -> int | Awaitable[int]:
        """
        Return the length of the list ``name``

        For more information see https://valkey.io/commands/llen
        """
        return self.execute_command("LLEN", name, keys=[name])

    @overload
    def lpop(
        self: SyncClientProtocol,
        name: KeyT,
        count: None = None,
    ) -> StringTypeT | None: ...

    @overload
    def lpop(
        self: SyncClientProtocol,
        name: KeyT,
        count: int,
    ) -> list[StringTypeT] | None: ...

    @overload
    def lpop(
        self: AsyncClientProtocol,
        name: KeyT,
        count: None = None,
    ) -> Awaitable[StringTypeT | None]: ...

    @overload
    def lpop(
        self: AsyncClientProtocol,
        name: KeyT,
        count: int,
    ) -> Awaitable[list[StringTypeT] | None]: ...

    def lpop(
        self,
        name: KeyT,
        count: int | None = None,
    ) -> (
        StringTypeT
        | list[StringTypeT]
        | None
        | Awaitable[StringTypeT | None]
        | Awaitable[list[StringTypeT] | None]
    ):
        """
        Removes and returns the first elements of the list ``name``.

        By default, the command pops a single element from the beginning of
        the list. When provided with the optional ``count`` argument, the reply
        will consist of up to count elements, depending on the list's length.

        For more information see https://valkey.io/commands/lpop
        """
        if count is not None:
            return self.execute_command("LPOP", name, count)
        else:
            return self.execute_command("LPOP", name)

    @overload
    def lpush(self: SyncClientProtocol, name: KeyT, *values: EncodableT) -> int: ...

    @overload
    def lpush(
        self: AsyncClientProtocol, name: KeyT, *values: EncodableT
    ) -> Awaitable[int]: ...

    def lpush(self, name: KeyT, *values: EncodableT) -> int | Awaitable[int]:
        """
        Push ``values`` onto the head of the list ``name``

        For more information see https://valkey.io/commands/lpush
        """
        return self.execute_command("LPUSH", name, *values)

    @overload
    def lpushx(self: SyncClientProtocol, name: KeyT, *values: EncodableT) -> int: ...

    @overload
    def lpushx(
        self: AsyncClientProtocol, name: KeyT, *values: EncodableT
    ) -> Awaitable[int]: ...

    def lpushx(self, name: KeyT, *values: EncodableT) -> int | Awaitable[int]:
        """
        Push ``value`` onto the head of the list ``name`` if ``name`` exists

        For more information see https://valkey.io/commands/lpushx
        """
        return self.execute_command("LPUSHX", name, *values)

    @overload
    def lrange(
        self: SyncClientProtocol, name: KeyT, start: int, end: int
    ) -> list[StringTypeT]: ...

    @overload
    def lrange(
        self: AsyncClientProtocol, name: KeyT, start: int, end: int
    ) -> Awaitable[list[StringTypeT]]: ...

    def lrange(
        self, name: KeyT, start: int, end: int
    ) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """
        Return a slice of the list ``name`` between
        position ``start`` and ``end``

        ``start`` and ``end`` can be negative numbers just like
        Python slicing notation

        For more information see https://valkey.io/commands/lrange
        """
        return self.execute_command("LRANGE", name, start, end, keys=[name])

    @overload
    def lrem(
        self: SyncClientProtocol, name: KeyT, count: int, value: EncodableT
    ) -> int: ...

    @overload
    def lrem(
        self: AsyncClientProtocol, name: KeyT, count: int, value: EncodableT
    ) -> Awaitable[int]: ...

    def lrem(self, name: KeyT, count: int, value: EncodableT) -> int | Awaitable[int]:
        """
        Remove the first ``count`` occurrences of elements equal to ``value``
        from the list stored at ``name``.

        The count argument influences the operation in the following ways:
            count > 0: Remove elements equal to value moving from head to tail.
            count < 0: Remove elements equal to value moving from tail to head.
            count = 0: Remove all elements equal to value.

            For more information see https://valkey.io/commands/lrem
        """
        return self.execute_command("LREM", name, count, value)

    @overload
    def lset(
        self: SyncClientProtocol, name: KeyT, index: int, value: EncodableT
    ) -> Literal[True]: ...

    @overload
    def lset(
        self: AsyncClientProtocol, name: KeyT, index: int, value: EncodableT
    ) -> Awaitable[Literal[True]]: ...

    def lset(
        self, name: KeyT, index: int, value: EncodableT
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Set element at ``index`` of list ``name`` to ``value``

        For more information see https://valkey.io/commands/lset
        """
        return self.execute_command("LSET", name, index, value)

    @overload
    def ltrim(
        self: SyncClientProtocol, name: KeyT, start: int, end: int
    ) -> Literal[True]: ...

    @overload
    def ltrim(
        self: AsyncClientProtocol, name: KeyT, start: int, end: int
    ) -> Awaitable[Literal[True]]: ...

    def ltrim(
        self, name: KeyT, start: int, end: int
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Trim the list ``name``, removing all values not within the slice
        between ``start`` and ``end``

        ``start`` and ``end`` can be negative numbers just like
        Python slicing notation

        For more information see https://valkey.io/commands/ltrim
        """
        return self.execute_command("LTRIM", name, start, end)

    @overload
    def rpop(
        self: SyncClientProtocol,
        name: KeyT,
        count: None = None,
    ) -> StringTypeT | None: ...

    @overload
    def rpop(
        self: SyncClientProtocol,
        name: KeyT,
        count: int,
    ) -> list[StringTypeT] | None: ...

    @overload
    def rpop(
        self: AsyncClientProtocol,
        name: KeyT,
        count: None = None,
    ) -> Awaitable[StringTypeT | None]: ...

    @overload
    def rpop(
        self: AsyncClientProtocol,
        name: KeyT,
        count: int,
    ) -> Awaitable[list[StringTypeT] | None]: ...

    def rpop(
        self,
        name: KeyT,
        count: int | None = None,
    ) -> (
        StringTypeT
        | list[StringTypeT]
        | None
        | Awaitable[StringTypeT | None]
        | Awaitable[list[StringTypeT] | None]
    ):
        """
        Removes and returns the last elements of the list ``name``.

        By default, the command pops a single element from the end of the list.
        When provided with the optional ``count`` argument, the reply will
        consist of up to count elements, depending on the list's length.

        For more information see https://valkey.io/commands/rpop
        """
        if count is not None:
            return self.execute_command("RPOP", name, count)
        else:
            return self.execute_command("RPOP", name)

    @overload
    def rpoplpush(
        self: SyncClientProtocol, src: KeyT, dst: KeyT
    ) -> StringTypeT | None: ...

    @overload
    def rpoplpush(
        self: AsyncClientProtocol, src: KeyT, dst: KeyT
    ) -> Awaitable[StringTypeT | None]: ...

    def rpoplpush(
        self, src: KeyT, dst: KeyT
    ) -> StringTypeT | None | Awaitable[StringTypeT | None]:
        """
        RPOP a value off of the ``src`` list and atomically LPUSH it
        on to the ``dst`` list.  Returns the value.

        For more information see https://valkey.io/commands/rpoplpush
        """
        return self.execute_command("RPOPLPUSH", src, dst)

    @overload
    def rpush(self: SyncClientProtocol, name: KeyT, *values: EncodableT) -> int: ...

    @overload
    def rpush(
        self: AsyncClientProtocol, name: KeyT, *values: EncodableT
    ) -> Awaitable[int]: ...

    def rpush(self, name: KeyT, *values: EncodableT) -> int | Awaitable[int]:
        """
        Push ``values`` onto the tail of the list ``name``

        For more information see https://valkey.io/commands/rpush
        """
        return self.execute_command("RPUSH", name, *values)

    @overload
    def rpushx(self: SyncClientProtocol, name: KeyT, *values: EncodableT) -> int: ...

    @overload
    def rpushx(
        self: AsyncClientProtocol, name: KeyT, *values: EncodableT
    ) -> Awaitable[int]: ...

    def rpushx(self, name: KeyT, *values: EncodableT) -> int | Awaitable[int]:
        """
        Push ``value`` onto the tail of the list ``name`` if ``name`` exists

        For more information see https://valkey.io/commands/rpushx
        """
        return self.execute_command("RPUSHX", name, *values)

    @overload
    def lpos(
        self: SyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        rank: int | None = None,
        count: None = None,
        maxlen: int | None = None,
    ) -> int | None: ...

    @overload
    def lpos(
        self: SyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        rank: int | None = None,
        *,
        count: int,
        maxlen: int | None = None,
    ) -> list[int]: ...

    @overload
    def lpos(
        self: SyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        rank: int | None,
        count: int,
        maxlen: int | None = None,
    ) -> list[int]: ...

    @overload
    def lpos(
        self: AsyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        rank: int | None = None,
        count: None = None,
        maxlen: int | None = None,
    ) -> Awaitable[int | None]: ...

    @overload
    def lpos(
        self: AsyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        rank: int | None = None,
        *,
        count: int,
        maxlen: int | None = None,
    ) -> Awaitable[list[int]]: ...

    @overload
    def lpos(
        self: AsyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        rank: int | None,
        count: int,
        maxlen: int | None = None,
    ) -> Awaitable[list[int]]: ...

    def lpos(
        self,
        name: KeyT,
        value: EncodableT,
        rank: int | None = None,
        count: int | None = None,
        maxlen: int | None = None,
    ) -> int | None | list[int] | Awaitable[int | None] | Awaitable[list[int]]:
        """
        Get position of ``value`` within the list ``name``

         If specified, ``rank`` indicates the "rank" of the first element to
         return in case there are multiple copies of ``value`` in the list.
         By default, LPOS returns the position of the first occurrence of
         ``value`` in the list. When ``rank`` 2, LPOS returns the position of
         the second ``value`` in the list. If ``rank`` is negative, LPOS
         searches the list in reverse. For example, -1 would return the
         position of the last occurrence of ``value`` and -2 would return the
         position of the next to last occurrence of ``value``.

         If specified, ``count`` indicates that LPOS should return a list of
         up to ``count`` positions. A ``count`` of 2 would return a list of
         up to 2 positions. A ``count`` of 0 returns a list of all positions
         matching ``value``. When ``count`` is specified and but ``value``
         does not exist in the list, an empty list is returned.

         If specified, ``maxlen`` indicates the maximum number of list
         elements to scan. A ``maxlen`` of 1000 will only return the
         position(s) of items within the first 1000 entries in the list.
         A ``maxlen`` of 0 (the default) will scan the entire list.

         For more information see https://valkey.io/commands/lpos
        """
        pieces: list[EncodableT] = [name, value]
        if rank is not None:
            pieces.extend(["RANK", rank])

        if count is not None:
            pieces.extend(["COUNT", count])

        if maxlen is not None:
            pieces.extend(["MAXLEN", maxlen])

        return self.execute_command("LPOS", *pieces, keys=[name])

    @overload
    def sort(
        self: SyncClientProtocol,
        name: KeyT,
        start: int | None = None,
        num: int | None = None,
        by: KeyT | None = None,
        get: KeyT | Sequence[KeyT] | None = None,
        desc: bool = False,
        alpha: bool = False,
        store: None = None,
        groups: Literal[False] = False,
    ) -> list[StringTypeT]: ...

    @overload
    def sort(
        self: SyncClientProtocol,
        name: KeyT,
        start: int | None = None,
        num: int | None = None,
        by: KeyT | None = None,
        get: KeyT | Sequence[KeyT] | None = None,
        desc: bool = False,
        alpha: bool = False,
        store: None = None,
        *,
        groups: Literal[True],
    ) -> list[tuple[StringTypeT, ...]]: ...

    @overload
    def sort(
        self: SyncClientProtocol,
        name: KeyT,
        start: int | None = None,
        num: int | None = None,
        by: KeyT | None = None,
        get: KeyT | Sequence[KeyT] | None = None,
        desc: bool = False,
        alpha: bool = False,
        *,
        store: KeyT,
        groups: bool = False,
    ) -> int: ...

    @overload
    def sort(
        self: SyncClientProtocol,
        name: KeyT,
        start: int | None,
        num: int | None,
        by: KeyT | None,
        get: KeyT | Sequence[KeyT] | None,
        desc: bool,
        alpha: bool,
        store: KeyT,
        groups: bool = False,
    ) -> int: ...

    @overload
    def sort(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int | None = None,
        num: int | None = None,
        by: KeyT | None = None,
        get: KeyT | Sequence[KeyT] | None = None,
        desc: bool = False,
        alpha: bool = False,
        store: None = None,
        groups: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT]]: ...

    @overload
    def sort(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int | None = None,
        num: int | None = None,
        by: KeyT | None = None,
        get: KeyT | Sequence[KeyT] | None = None,
        desc: bool = False,
        alpha: bool = False,
        store: None = None,
        *,
        groups: Literal[True],
    ) -> Awaitable[list[tuple[StringTypeT, ...]]]: ...

    @overload
    def sort(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int | None = None,
        num: int | None = None,
        by: KeyT | None = None,
        get: KeyT | Sequence[KeyT] | None = None,
        desc: bool = False,
        alpha: bool = False,
        *,
        store: KeyT,
        groups: bool = False,
    ) -> Awaitable[int]: ...

    @overload
    def sort(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int | None,
        num: int | None,
        by: KeyT | None,
        get: KeyT | Sequence[KeyT] | None,
        desc: bool,
        alpha: bool,
        store: KeyT,
        groups: bool = False,
    ) -> Awaitable[int]: ...

    def sort(
        self,
        name: KeyT,
        start: int | None = None,
        num: int | None = None,
        by: KeyT | None = None,
        get: KeyT | Sequence[KeyT] | None = None,
        desc: bool = False,
        alpha: bool = False,
        store: KeyT | None = None,
        groups: bool = False,
    ) -> (
        list[StringTypeT]
        | list[tuple[StringTypeT, ...]]
        | int
        | Awaitable[list[StringTypeT] | list[tuple[StringTypeT, ...]]]
        | Awaitable[int]
    ):
        """
        Sort and return the list, set or sorted set at ``name``.

        ``start`` and ``num`` allow for paging through the sorted data

        ``by`` allows using an external key to weight and sort the items.
            Use an "*" to indicate where in the key the item value is located

        ``get`` allows for returning items from external keys rather than the
            sorted data itself.  Use an "*" to indicate where in the key
            the item value is located

        ``desc`` allows for reversing the sort

        ``alpha`` allows for sorting lexicographically rather than numerically

        ``store`` allows for storing the result of the sort into
            the key ``store``

        ``groups`` if set to True and if ``get`` contains at least two
            elements, sort will return a list of tuples, each containing the
            values fetched from the arguments to ``get``.

        For more information see https://valkey.io/commands/sort
        """
        if (start is not None and num is None) or (num is not None and start is None):
            raise DataError("``start`` and ``num`` must both be specified")

        pieces: list[EncodableT] = [name]
        if by is not None:
            pieces.extend([b"BY", by])
        if start is not None and num is not None:
            pieces.extend([b"LIMIT", start, num])
        if get is not None:
            # If get is a string assume we want to get a single value.
            # Otherwise assume it's an iterable and we want to get multiple
            # values. We can't just iterate blindly because strings are
            # iterable.
            if isinstance(get, (bytes, str)):
                pieces.extend([b"GET", get])
            else:
                for g in get:
                    pieces.extend([b"GET", g])
        if desc:
            pieces.append(b"DESC")
        if alpha:
            pieces.append(b"ALPHA")
        if store is not None:
            pieces.extend([b"STORE", store])
        if groups:
            if not get or isinstance(get, (bytes, str)) or len(get) < 2:
                raise DataError(
                    'when using "groups" the "get" argument '
                    "must be specified and contain at least "
                    "two keys"
                )

        options = {"groups": len(get) if groups else None}
        options["keys"] = [name]
        return self.execute_command("SORT", *pieces, **options)

    @overload
    def sort_ro(
        self: SyncClientProtocol,
        key: KeyT,
        start: int | None = None,
        num: int | None = None,
        by: KeyT | None = None,
        get: KeyT | Sequence[KeyT] | None = None,
        desc: bool = False,
        alpha: bool = False,
    ) -> list[StringTypeT]: ...

    @overload
    def sort_ro(
        self: AsyncClientProtocol,
        key: KeyT,
        start: int | None = None,
        num: int | None = None,
        by: KeyT | None = None,
        get: KeyT | Sequence[KeyT] | None = None,
        desc: bool = False,
        alpha: bool = False,
    ) -> Awaitable[list[StringTypeT]]: ...

    def sort_ro(
        self,
        key: KeyT,
        start: int | None = None,
        num: int | None = None,
        by: KeyT | None = None,
        get: KeyT | Sequence[KeyT] | None = None,
        desc: bool = False,
        alpha: bool = False,
    ) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """
        Returns the elements contained in the list, set or sorted set at key.
        (read-only variant of the SORT command)

        ``start`` and ``num`` allow for paging through the sorted data

        ``by`` allows using an external key to weight and sort the items.
            Use an "*" to indicate where in the key the item value is located

        ``get`` allows for returning items from external keys rather than the
            sorted data itself.  Use an "*" to indicate where in the key
            the item value is located

        ``desc`` allows for reversing the sort

        ``alpha`` allows for sorting lexicographically rather than numerically

        For more information see https://valkey.io/commands/sort_ro
        """
        return self.sort(
            key, start=start, num=num, by=by, get=get, desc=desc, alpha=alpha
        )


AsyncListCommands = ListCommands


class ScanCommands(CommandsProtocol):
    """
    Valkey SCAN commands.
    see: https://valkey.io/commands/scan
    """

    @overload
    def scan(
        self: SyncClientProtocol,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
        _type: str | None = None,
        **kwargs,
    ) -> tuple[int, list[StringTypeT]]: ...

    @overload
    def scan(
        self: AsyncClientProtocol,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
        _type: str | None = None,
        **kwargs,
    ) -> Awaitable[tuple[int, list[StringTypeT]]]: ...

    def scan(
        self,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
        _type: str | None = None,
        **kwargs,
    ) -> tuple[int, list[StringTypeT]] | Awaitable[tuple[int, list[StringTypeT]]]:
        """
        Incrementally return lists of key names. Also return a cursor
        indicating the scan position. In ValkeyCluster, the cursors are returned
        as a dictionary with the primary node name as the key and the cursor as
        the value.

        ``match`` allows for filtering the keys by pattern

        ``count`` provides a hint to Valkey about the number of keys to
            return per batch.

        ``_type`` filters the returned values by a particular Valkey type.
            Stock Valkey instances allow for the following types:
            HASH, LIST, SET, STREAM, STRING, ZSET
            Additionally, Valkey modules can expose other types as well.

        For more information see https://valkey.io/commands/scan
        """
        pieces: list[EncodableT] = [cursor]
        if match is not None:
            pieces.extend([b"MATCH", match])
        if count is not None:
            pieces.extend([b"COUNT", count])
        if _type is not None:
            pieces.extend([b"TYPE", _type])
        return self.execute_command("SCAN", *pieces, **kwargs)

    def scan_iter(
        self,
        match: PatternT | None = None,
        count: int | None = None,
        _type: str | None = None,
        **kwargs,
    ) -> Iterator[StringTypeT]:
        """
        Make an iterator using the SCAN command so that the client doesn't
        need to remember the cursor position.

        ``match`` allows for filtering the keys by pattern

        ``count`` provides a hint to Valkey about the number of keys to
            return per batch.

        ``_type`` filters the returned values by a particular Valkey type.
            Stock Valkey instances allow for the following types:
            HASH, LIST, SET, STREAM, STRING, ZSET
            Additionally, Valkey modules can expose other types as well.
        """
        cursor = 0
        while True:
            cursor, data = self.scan(
                cursor=cursor, match=match, count=count, _type=_type, **kwargs
            )
            yield from data
            if cursor == 0:
                break

    @overload
    def sscan(
        self: SyncClientProtocol,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
    ) -> tuple[int, list[StringTypeT]]: ...

    @overload
    def sscan(
        self: AsyncClientProtocol,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
    ) -> Awaitable[tuple[int, list[StringTypeT]]]: ...

    def sscan(
        self,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
    ) -> tuple[int, list[StringTypeT]] | Awaitable[tuple[int, list[StringTypeT]]]:
        """
        Incrementally return lists of elements in a set. Also return a cursor
        indicating the scan position.

        ``match`` allows for filtering the keys by pattern

        ``count`` allows for hint the minimum number of returns

        For more information see https://valkey.io/commands/sscan
        """
        pieces: list[EncodableT] = [name, cursor]
        if match is not None:
            pieces.extend([b"MATCH", match])
        if count is not None:
            pieces.extend([b"COUNT", count])
        return self.execute_command("SSCAN", *pieces)

    def sscan_iter(
        self,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
    ) -> Iterator[StringTypeT]:
        """
        Make an iterator using the SSCAN command so that the client doesn't
        need to remember the cursor position.

        ``match`` allows for filtering the keys by pattern

        ``count`` allows for hint the minimum number of returns
        """
        cursor = 0
        while True:
            cursor, data = self.sscan(name, cursor=cursor, match=match, count=count)
            yield from data
            if cursor == 0:
                break

    @overload
    def hscan(
        self: SyncClientProtocol,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
        no_values: Literal[False] | None = None,
    ) -> tuple[int, dict[StringTypeT, StringTypeT]]: ...

    @overload
    def hscan(
        self: AsyncClientProtocol,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
        no_values: Literal[False] | None = None,
    ) -> Awaitable[tuple[int, dict[StringTypeT, StringTypeT]]]: ...

    @overload
    def hscan(
        self: SyncClientProtocol,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
        *,
        no_values: Literal[True],
    ) -> tuple[int, list[StringTypeT]]: ...

    @overload
    def hscan(
        self: AsyncClientProtocol,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
        *,
        no_values: Literal[True],
    ) -> Awaitable[tuple[int, list[StringTypeT]]]: ...

    @overload
    def hscan(
        self: SyncClientProtocol,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
        no_values: bool | None = None,
    ) -> tuple[int, dict[StringTypeT, StringTypeT] | list[StringTypeT]]: ...

    @overload
    def hscan(
        self: AsyncClientProtocol,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
        no_values: bool | None = None,
    ) -> Awaitable[tuple[int, dict[StringTypeT, StringTypeT] | list[StringTypeT]]]: ...

    def hscan(
        self,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
        no_values: bool | None = None,
    ) -> (
        tuple[int, dict[StringTypeT, StringTypeT] | list[StringTypeT]]
        | Awaitable[tuple[int, dict[StringTypeT, StringTypeT] | list[StringTypeT]]]
    ):
        """
        Incrementally return key/value slices in a hash. Also return a cursor
        indicating the scan position.

        ``match`` allows for filtering the keys by pattern

        ``count`` allows for hint the minimum number of returns

        ``no_values`` indicates to return only the keys, without values.

        For more information see https://valkey.io/commands/hscan
        """
        pieces: list[EncodableT] = [name, cursor]
        if match is not None:
            pieces.extend([b"MATCH", match])
        if count is not None:
            pieces.extend([b"COUNT", count])
        if no_values:
            pieces.extend([b"NOVALUES"])
        return self.execute_command("HSCAN", *pieces, no_values=no_values)

    @overload
    def hscan_iter(
        self,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
        no_values: Literal[False] | None = None,
    ) -> Iterator[tuple[StringTypeT, StringTypeT]]: ...

    @overload
    def hscan_iter(
        self,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
        *,
        no_values: Literal[True],
    ) -> Iterator[StringTypeT]: ...

    @overload
    def hscan_iter(
        self,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
        no_values: bool | None = None,
    ) -> Iterator[tuple[StringTypeT, StringTypeT]] | Iterator[StringTypeT]: ...

    def hscan_iter(
        self,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
        no_values: bool | None = None,
    ) -> Iterator[tuple[StringTypeT, StringTypeT]] | Iterator[StringTypeT]:
        """
        Make an iterator using the HSCAN command so that the client doesn't
        need to remember the cursor position.

        ``match`` allows for filtering the keys by pattern

        ``count`` allows for hint the minimum number of returns

        ``no_values`` indicates to return only the keys, without values
        """
        cursor = 0
        while True:
            cursor, data = self.hscan(
                name, cursor=cursor, match=match, count=count, no_values=no_values
            )
            if no_values:
                yield from data
            else:
                yield from data.items()
            if cursor == 0:
                break

    @overload
    def zscan(
        self: SyncClientProtocol,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
    ) -> tuple[int, list[tuple[StringTypeT, float]]]: ...

    @overload
    def zscan(
        self: AsyncClientProtocol,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
    ) -> Awaitable[tuple[int, list[tuple[StringTypeT, float]]]]: ...

    @overload
    def zscan(
        self: SyncClientProtocol,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
        *,
        score_cast_func: Callable[[StringTypeT], _ScoreCastReturnT],
    ) -> tuple[int, list[tuple[StringTypeT, _ScoreCastReturnT]]]: ...

    @overload
    def zscan(
        self: AsyncClientProtocol,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
        *,
        score_cast_func: Callable[[StringTypeT], _ScoreCastReturnT],
    ) -> Awaitable[tuple[int, list[tuple[StringTypeT, _ScoreCastReturnT]]]]: ...

    @overload
    def zscan(
        self: SyncClientProtocol,
        name: KeyT,
        cursor: int,
        match: PatternT | None,
        count: int | None,
        score_cast_func: Callable[[StringTypeT], _ScoreCastReturnT],
    ) -> tuple[int, list[tuple[StringTypeT, _ScoreCastReturnT]]]: ...

    @overload
    def zscan(
        self: AsyncClientProtocol,
        name: KeyT,
        cursor: int,
        match: PatternT | None,
        count: int | None,
        score_cast_func: Callable[[StringTypeT], _ScoreCastReturnT],
    ) -> Awaitable[tuple[int, list[tuple[StringTypeT, _ScoreCastReturnT]]]]: ...

    def zscan(
        self,
        name: KeyT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
        score_cast_func: Callable[[StringTypeT], Any] = float,
    ) -> (
        tuple[int, list[tuple[StringTypeT, Any]]]
        | Awaitable[tuple[int, list[tuple[StringTypeT, Any]]]]
    ):
        """
        Incrementally return lists of elements in a sorted set. Also return a
        cursor indicating the scan position.

        ``match`` allows for filtering the keys by pattern

        ``count`` allows for hint the minimum number of returns

        ``score_cast_func`` a callable used to cast the score return value

        For more information see https://valkey.io/commands/zscan
        """
        pieces = [name, cursor]
        if match is not None:
            pieces.extend([b"MATCH", match])
        if count is not None:
            pieces.extend([b"COUNT", count])
        options = {"score_cast_func": score_cast_func}
        return self.execute_command("ZSCAN", *pieces, **options)

    @overload
    def zscan_iter(
        self,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
    ) -> Iterator[tuple[StringTypeT, float]]: ...

    @overload
    def zscan_iter(
        self,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
        *,
        score_cast_func: Callable[[StringTypeT], _ScoreCastReturnT],
    ) -> Iterator[tuple[StringTypeT, _ScoreCastReturnT]]: ...

    @overload
    def zscan_iter(
        self,
        name: KeyT,
        match: PatternT | None,
        count: int | None,
        score_cast_func: Callable[[StringTypeT], _ScoreCastReturnT],
    ) -> Iterator[tuple[StringTypeT, _ScoreCastReturnT]]: ...

    def zscan_iter(
        self,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
        score_cast_func: Callable[[StringTypeT], Any] = float,
    ) -> Iterator[tuple[StringTypeT, Any]]:
        """
        Make an iterator using the ZSCAN command so that the client doesn't
        need to remember the cursor position.

        ``match`` allows for filtering the keys by pattern

        ``count`` allows for hint the minimum number of returns

        ``score_cast_func`` a callable used to cast the score return value
        """
        cursor = 0
        while True:
            cursor, data = self.zscan(
                name,
                cursor=cursor,
                match=match,
                count=count,
                score_cast_func=score_cast_func,
            )
            yield from data
            if cursor == 0:
                break


class AsyncScanCommands(ScanCommands):
    async def scan_iter(
        self,
        match: PatternT | None = None,
        count: int | None = None,
        _type: str | None = None,
        **kwargs,
    ) -> AsyncIterator[StringTypeT]:
        """
        Make an iterator using the SCAN command so that the client doesn't
        need to remember the cursor position.

        ``match`` allows for filtering the keys by pattern

        ``count`` provides a hint to Valkey about the number of keys to
            return per batch.

        ``_type`` filters the returned values by a particular Valkey type.
            Stock Valkey instances allow for the following types:
            HASH, LIST, SET, STREAM, STRING, ZSET
            Additionally, Valkey modules can expose other types as well.
        """
        cursor = 0
        while True:
            cursor, data = await self.scan(
                cursor=cursor, match=match, count=count, _type=_type, **kwargs
            )
            for d in data:
                yield d
            if cursor == 0:
                break

    async def sscan_iter(
        self,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
    ) -> AsyncIterator[StringTypeT]:
        """
        Make an iterator using the SSCAN command so that the client doesn't
        need to remember the cursor position.

        ``match`` allows for filtering the keys by pattern

        ``count`` allows for hint the minimum number of returns
        """
        cursor = 0
        while True:
            cursor, data = await self.sscan(
                name, cursor=cursor, match=match, count=count
            )
            for d in data:
                yield d
            if cursor == 0:
                break

    @overload
    def hscan_iter(
        self: AsyncClientProtocol,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
        no_values: Literal[False] | None = None,
    ) -> AsyncIterator[tuple[StringTypeT, StringTypeT]]: ...

    @overload
    def hscan_iter(
        self: AsyncClientProtocol,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
        *,
        no_values: Literal[True],
    ) -> AsyncIterator[StringTypeT]: ...

    @overload
    def hscan_iter(
        self: AsyncClientProtocol,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
        no_values: bool | None = None,
    ) -> (
        AsyncIterator[tuple[StringTypeT, StringTypeT]] | AsyncIterator[StringTypeT]
    ): ...

    async def hscan_iter(
        self,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
        no_values: bool | None = None,
    ) -> AsyncIterator[tuple[StringTypeT, StringTypeT]] | AsyncIterator[StringTypeT]:
        """
        Make an iterator using the HSCAN command so that the client doesn't
        need to remember the cursor position.

        ``match`` allows for filtering the keys by pattern

        ``count`` allows for hint the minimum number of returns

        ``no_values`` indicates to return only the keys, without values
        """
        cursor = 0
        while True:
            cursor, data = await self.hscan(
                name, cursor=cursor, match=match, count=count, no_values=no_values
            )
            if no_values:
                for it in data:
                    yield it
            else:
                for it in data.items():
                    yield it
            if cursor == 0:
                break

    @overload
    def zscan_iter(
        self: AsyncClientProtocol,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
    ) -> AsyncIterator[tuple[StringTypeT, float]]: ...

    @overload
    def zscan_iter(
        self: AsyncClientProtocol,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
        *,
        score_cast_func: Callable[[StringTypeT], _ScoreCastReturnT],
    ) -> AsyncIterator[tuple[StringTypeT, _ScoreCastReturnT]]: ...

    @overload
    def zscan_iter(
        self: AsyncClientProtocol,
        name: KeyT,
        match: PatternT | None,
        count: int | None,
        score_cast_func: Callable[[StringTypeT], _ScoreCastReturnT],
    ) -> AsyncIterator[tuple[StringTypeT, _ScoreCastReturnT]]: ...

    async def zscan_iter(
        self,
        name: KeyT,
        match: PatternT | None = None,
        count: int | None = None,
        score_cast_func: Callable[[StringTypeT], Any] = float,
    ) -> AsyncIterator[tuple[StringTypeT, Any]]:
        """
        Make an iterator using the ZSCAN command so that the client doesn't
        need to remember the cursor position.

        ``match`` allows for filtering the keys by pattern

        ``count`` allows for hint the minimum number of returns

        ``score_cast_func`` a callable used to cast the score return value
        """
        cursor = 0
        while True:
            cursor, data = await self.zscan(
                name,
                cursor=cursor,
                match=match,
                count=count,
                score_cast_func=score_cast_func,
            )
            for d in data:
                yield d
            if cursor == 0:
                break


class SetCommands(CommandsProtocol):
    """
    Valkey commands for Set data type.
    see: https://valkey.io/topics/data-types#sets
    """

    @overload
    def sadd(self: SyncClientProtocol, name: KeyT, *values: FieldT) -> int: ...

    @overload
    def sadd(
        self: AsyncClientProtocol, name: KeyT, *values: FieldT
    ) -> Awaitable[int]: ...

    def sadd(self, name: KeyT, *values: FieldT) -> int | Awaitable[int]:
        """
        Add ``value(s)`` to set ``name``

        For more information see https://valkey.io/commands/sadd
        """
        return self.execute_command("SADD", name, *values)

    @overload
    def scard(self: SyncClientProtocol, name: KeyT) -> int: ...

    @overload
    def scard(self: AsyncClientProtocol, name: KeyT) -> Awaitable[int]: ...

    def scard(self, name: KeyT) -> int | Awaitable[int]:
        """
        Return the number of elements in set ``name``

        For more information see https://valkey.io/commands/scard
        """
        return self.execute_command("SCARD", name, keys=[name])

    @overload
    def sdiff(
        self: SyncClientProtocol, keys: KeysT, *args: KeyT
    ) -> list[StringTypeT]: ...

    @overload
    def sdiff(
        self: AsyncClientProtocol, keys: KeysT, *args: KeyT
    ) -> Awaitable[list[StringTypeT]]: ...

    def sdiff(
        self, keys: KeysT, *args: KeyT
    ) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """
        Return the difference of sets specified by ``keys``

        For more information see https://valkey.io/commands/sdiff
        """
        all_args = list_or_args(keys, args)
        return self.execute_command("SDIFF", *all_args, keys=all_args)

    @overload
    def sdiffstore(
        self: SyncClientProtocol, dest: KeyT, keys: KeysT, *args: KeyT
    ) -> int: ...

    @overload
    def sdiffstore(
        self: AsyncClientProtocol, dest: KeyT, keys: KeysT, *args: KeyT
    ) -> Awaitable[int]: ...

    def sdiffstore(self, dest: KeyT, keys: KeysT, *args: KeyT) -> int | Awaitable[int]:
        """
        Store the difference of sets specified by ``keys`` into a new
        set named ``dest``.  Returns the number of keys in the new set.

        For more information see https://valkey.io/commands/sdiffstore
        """
        all_args = list_or_args(keys, args)
        return self.execute_command("SDIFFSTORE", dest, *all_args)

    @overload
    def sinter(
        self: SyncClientProtocol, keys: KeysT, *args: KeyT
    ) -> list[StringTypeT]: ...

    @overload
    def sinter(
        self: AsyncClientProtocol, keys: KeysT, *args: KeyT
    ) -> Awaitable[list[StringTypeT]]: ...

    def sinter(
        self, keys: KeysT, *args: KeyT
    ) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """
        Return the intersection of sets specified by ``keys``

        For more information see https://valkey.io/commands/sinter
        """
        all_args = list_or_args(keys, args)
        return self.execute_command("SINTER", *all_args, keys=all_args)

    @overload
    def sintercard(
        self: SyncClientProtocol,
        numkeys: int,
        keys: Iterable[KeyT],
        limit: int = 0,
    ) -> int: ...

    @overload
    def sintercard(
        self: AsyncClientProtocol,
        numkeys: int,
        keys: Iterable[KeyT],
        limit: int = 0,
    ) -> Awaitable[int]: ...

    def sintercard(
        self,
        numkeys: int,
        keys: Iterable[KeyT],
        limit: int = 0,
    ) -> int | Awaitable[int]:
        """
        Return the cardinality of the intersect of multiple sets specified by ``keys``.

        When LIMIT provided (defaults to 0 and means unlimited), if the intersection
        cardinality reaches limit partway through the computation, the algorithm will
        exit and yield limit as the cardinality

        For more information see https://valkey.io/commands/sintercard
        """
        args = [numkeys, *keys, "LIMIT", limit]
        return self.execute_command("SINTERCARD", *args, keys=keys)

    @overload
    def sinterstore(
        self: SyncClientProtocol, dest: KeyT, keys: KeysT, *args: KeyT
    ) -> int: ...

    @overload
    def sinterstore(
        self: AsyncClientProtocol, dest: KeyT, keys: KeysT, *args: KeyT
    ) -> Awaitable[int]: ...

    def sinterstore(self, dest: KeyT, keys: KeysT, *args: KeyT) -> int | Awaitable[int]:
        """
        Store the intersection of sets specified by ``keys`` into a new
        set named ``dest``.  Returns the number of keys in the new set.

        For more information see https://valkey.io/commands/sinterstore
        """
        all_args = list_or_args(keys, args)
        return self.execute_command("SINTERSTORE", dest, *all_args)

    @overload
    def sismember(
        self: SyncClientProtocol, name: KeyT, value: FieldT
    ) -> Literal[0] | Literal[1]: ...

    @overload
    def sismember(
        self: AsyncClientProtocol, name: KeyT, value: FieldT
    ) -> Awaitable[Literal[0] | Literal[1]]: ...

    def sismember(
        self, name: KeyT, value: FieldT
    ) -> Literal[0] | Literal[1] | Awaitable[Literal[0] | Literal[1]]:
        """
        Return whether ``value`` is a member of set ``name``:
        - 1 if the value is a member of the set.
        - 0 if the value is not a member of the set or if key does not exist.

        For more information see https://valkey.io/commands/sismember
        """
        return self.execute_command("SISMEMBER", name, value, keys=[name])

    @overload
    def smembers(self: SyncClientProtocol, name: KeyT) -> list[StringTypeT]: ...

    @overload
    def smembers(
        self: AsyncClientProtocol, name: KeyT
    ) -> Awaitable[list[StringTypeT]]: ...

    def smembers(self, name: KeyT) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """
        Return all members of the set ``name``

        For more information see https://valkey.io/commands/smembers
        """
        return self.execute_command("SMEMBERS", name, keys=[name])

    @overload
    def smismember(
        self: SyncClientProtocol,
        name: KeyT,
        values: FieldT | Iterable[FieldT],
        *args: FieldT,
    ) -> list[Literal[0] | Literal[1]]: ...

    @overload
    def smismember(
        self: AsyncClientProtocol,
        name: KeyT,
        values: FieldT | Iterable[FieldT],
        *args: FieldT,
    ) -> Awaitable[list[Literal[0] | Literal[1]]]: ...

    def smismember(
        self,
        name: KeyT,
        values: FieldT | Iterable[FieldT],
        *args: FieldT,
    ) -> list[Literal[0] | Literal[1]] | Awaitable[list[Literal[0] | Literal[1]]]:
        """
        Return whether each value in ``values`` is a member of the set ``name``
        as a list of ``int`` in the order of ``values``:
        - 1 if the value is a member of the set.
        - 0 if the value is not a member of the set or if key does not exist.

        For more information see https://valkey.io/commands/smismember
        """
        all_args = list_or_args(values, args)  # type: ignore[arg-type]
        return self.execute_command("SMISMEMBER", name, *all_args, keys=[name])

    @overload
    def smove(
        self: SyncClientProtocol, src: KeyT, dst: KeyT, value: FieldT
    ) -> bool: ...

    @overload
    def smove(
        self: AsyncClientProtocol, src: KeyT, dst: KeyT, value: FieldT
    ) -> Awaitable[bool]: ...

    def smove(self, src: KeyT, dst: KeyT, value: FieldT) -> bool | Awaitable[bool]:
        """
        Move ``value`` from set ``src`` to set ``dst`` atomically

        For more information see https://valkey.io/commands/smove
        """
        return self.execute_command("SMOVE", src, dst, value)

    @overload
    def spop(
        self: SyncClientProtocol,
        name: KeyT,
        count: None = None,
    ) -> StringTypeT | None: ...

    @overload
    def spop(
        self: SyncClientProtocol,
        name: KeyT,
        count: int,
    ) -> list[StringTypeT]: ...

    @overload
    def spop(
        self: AsyncClientProtocol,
        name: KeyT,
        count: None = None,
    ) -> Awaitable[StringTypeT | None]: ...

    @overload
    def spop(
        self: AsyncClientProtocol,
        name: KeyT,
        count: int,
    ) -> Awaitable[list[StringTypeT]]: ...

    def spop(
        self,
        name: KeyT,
        count: int | None = None,
    ) -> (
        StringTypeT
        | list[StringTypeT]
        | None
        | Awaitable[StringTypeT | None]
        | Awaitable[list[StringTypeT]]
    ):
        """
        Remove and return a random member of set ``name``

        For more information see https://valkey.io/commands/spop
        """
        args = (count is not None) and [count] or []
        return self.execute_command("SPOP", name, *args)

    @overload
    def srandmember(
        self: SyncClientProtocol,
        name: KeyT,
        number: None = None,
    ) -> StringTypeT | None: ...

    @overload
    def srandmember(
        self: SyncClientProtocol,
        name: KeyT,
        number: int,
    ) -> list[StringTypeT]: ...

    @overload
    def srandmember(
        self: AsyncClientProtocol,
        name: KeyT,
        number: None = None,
    ) -> Awaitable[StringTypeT | None]: ...

    @overload
    def srandmember(
        self: AsyncClientProtocol,
        name: KeyT,
        number: int,
    ) -> Awaitable[list[StringTypeT]]: ...

    def srandmember(
        self,
        name: KeyT,
        number: int | None = None,
    ) -> (
        StringTypeT
        | list[StringTypeT]
        | None
        | Awaitable[StringTypeT | None]
        | Awaitable[list[StringTypeT]]
    ):
        """
        If ``number`` is None, returns a random member of set ``name``.

        If ``number`` is supplied, returns a list of ``number`` random
        members of set ``name``.

        For more information see https://valkey.io/commands/srandmember
        """
        args = (number is not None) and [number] or []
        return self.execute_command("SRANDMEMBER", name, *args)

    @overload
    def srem(self: SyncClientProtocol, name: KeyT, *values: FieldT) -> int: ...

    @overload
    def srem(
        self: AsyncClientProtocol, name: KeyT, *values: FieldT
    ) -> Awaitable[int]: ...

    def srem(self, name: KeyT, *values: FieldT) -> int | Awaitable[int]:
        """
        Remove ``values`` from set ``name``

        For more information see https://valkey.io/commands/srem
        """
        return self.execute_command("SREM", name, *values)

    @overload
    def sunion(
        self: SyncClientProtocol, keys: KeysT, *args: KeyT
    ) -> list[StringTypeT]: ...

    @overload
    def sunion(
        self: AsyncClientProtocol, keys: KeysT, *args: KeyT
    ) -> Awaitable[list[StringTypeT]]: ...

    def sunion(
        self, keys: KeysT, *args: KeyT
    ) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """
        Return the union of sets specified by ``keys``

        For more information see https://valkey.io/commands/sunion
        """
        all_args = list_or_args(keys, args)
        return self.execute_command("SUNION", *all_args, keys=all_args)

    @overload
    def sunionstore(
        self: SyncClientProtocol, dest: KeyT, keys: KeysT, *args: KeyT
    ) -> int: ...

    @overload
    def sunionstore(
        self: AsyncClientProtocol, dest: KeyT, keys: KeysT, *args: KeyT
    ) -> Awaitable[int]: ...

    def sunionstore(self, dest: KeyT, keys: KeysT, *args: KeyT) -> int | Awaitable[int]:
        """
        Store the union of sets specified by ``keys`` into a new
        set named ``dest``.  Returns the number of keys in the new set.

        For more information see https://valkey.io/commands/sunionstore
        """
        all_args = list_or_args(keys, args)
        return self.execute_command("SUNIONSTORE", dest, *all_args)


AsyncSetCommands = SetCommands


class StreamCommands(CommandsProtocol):
    """
    Valkey commands for Stream data type.
    see: https://valkey.io/topics/streams-intro
    """

    @overload
    def xack(
        self: SyncClientProtocol, name: KeyT, groupname: GroupT, *ids: StreamIdT
    ) -> int: ...

    @overload
    def xack(
        self: AsyncClientProtocol, name: KeyT, groupname: GroupT, *ids: StreamIdT
    ) -> Awaitable[int]: ...

    def xack(
        self, name: KeyT, groupname: GroupT, *ids: StreamIdT
    ) -> int | Awaitable[int]:
        """
        Acknowledges the successful processing of one or more messages.

        Args:
            name: name of the stream.
            groupname: name of the consumer group.
            *ids: message ids to acknowledge.

        For more information see https://valkey.io/commands/xack
        """
        return self.execute_command("XACK", name, groupname, *ids)

    @overload
    def xadd(
        self: SyncClientProtocol,
        name: KeyT,
        fields: Mapping[AnyFieldT, AnyEncodableT],
        id: StreamIdT = "*",
        maxlen: int | None = None,
        approximate: bool = True,
        nomkstream: bool = False,
        minid: StreamIdT | None = None,
        limit: int | None = None,
    ) -> StringTypeT | None: ...

    @overload
    def xadd(
        self: AsyncClientProtocol,
        name: KeyT,
        fields: Mapping[AnyFieldT, AnyEncodableT],
        id: StreamIdT = "*",
        maxlen: int | None = None,
        approximate: bool = True,
        nomkstream: bool = False,
        minid: StreamIdT | None = None,
        limit: int | None = None,
    ) -> Awaitable[StringTypeT | None]: ...

    def xadd(
        self,
        name: KeyT,
        fields: Mapping[AnyFieldT, AnyEncodableT],
        id: StreamIdT = "*",
        maxlen: int | None = None,
        approximate: bool = True,
        nomkstream: bool = False,
        minid: StreamIdT | None = None,
        limit: int | None = None,
    ) -> StringTypeT | None | Awaitable[StringTypeT | None]:
        """
        Add to a stream.
        name: name of the stream
        fields: dict of field/value pairs to insert into the stream
        id: Location to insert this record. By default it is appended.
        maxlen: truncate old stream members beyond this size.
        Can't be specified with minid.
        approximate: actual stream length may be slightly more than maxlen
        nomkstream: When set to true, do not make a stream
        minid: the minimum id in the stream to query.
        Can't be specified with maxlen.
        limit: specifies the maximum number of entries to retrieve

        For more information see https://valkey.io/commands/xadd
        """
        pieces: list[EncodableT] = []
        if maxlen is not None and minid is not None:
            raise DataError("Only one of ```maxlen``` or ```minid``` may be specified")

        if maxlen is not None:
            if not isinstance(maxlen, int) or maxlen < 0:
                raise DataError("XADD maxlen must be non-negative integer")
            pieces.append(b"MAXLEN")
            if approximate:
                pieces.append(b"~")
            pieces.append(str(maxlen))
        if minid is not None:
            pieces.append(b"MINID")
            if approximate:
                pieces.append(b"~")
            pieces.append(minid)
        if limit is not None:
            pieces.extend([b"LIMIT", limit])
        if nomkstream:
            pieces.append(b"NOMKSTREAM")
        pieces.append(id)
        if not isinstance(fields, dict) or len(fields) == 0:
            raise DataError("XADD fields must be a non-empty dict")
        for pair in fields.items():
            pieces.extend(pair)
        return self.execute_command("XADD", name, *pieces)

    @overload
    def xautoclaim(
        self: SyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
        min_idle_time: int,
        start_id: StreamIdT = "0-0",
        count: int | None = None,
        justid: Literal[False] = False,
    ) -> list[StringTypeT | list[StreamEntryT] | list[StringTypeT]]: ...

    @overload
    def xautoclaim(
        self: SyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
        min_idle_time: int,
        start_id: StreamIdT = "0-0",
        count: int | None = None,
        *,
        justid: Literal[True],
    ) -> list[StringTypeT]: ...

    @overload
    def xautoclaim(
        self: SyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
        min_idle_time: int,
        start_id: StreamIdT = "0-0",
        count: int | None = None,
        justid: bool = False,
    ) -> (
        list[StringTypeT] | list[StringTypeT | list[StreamEntryT] | list[StringTypeT]]
    ): ...

    @overload
    def xautoclaim(
        self: AsyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
        min_idle_time: int,
        start_id: StreamIdT = "0-0",
        count: int | None = None,
        justid: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT | list[StreamEntryT] | list[StringTypeT]]]: ...

    @overload
    def xautoclaim(
        self: AsyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
        min_idle_time: int,
        start_id: StreamIdT = "0-0",
        count: int | None = None,
        *,
        justid: Literal[True],
    ) -> Awaitable[list[StringTypeT]]: ...

    @overload
    def xautoclaim(
        self: AsyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
        min_idle_time: int,
        start_id: StreamIdT = "0-0",
        count: int | None = None,
        justid: bool = False,
    ) -> Awaitable[
        list[StringTypeT] | list[StringTypeT | list[StreamEntryT] | list[StringTypeT]]
    ]: ...

    def xautoclaim(
        self,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
        min_idle_time: int,
        start_id: StreamIdT = "0-0",
        count: int | None = None,
        justid: bool = False,
    ) -> (
        list[StringTypeT]
        | list[StringTypeT | list[StreamEntryT] | list[StringTypeT]]
        | Awaitable[
            list[StringTypeT]
            | list[StringTypeT | list[StreamEntryT] | list[StringTypeT]]
        ]
    ):
        """
        Transfers ownership of pending stream entries that match the specified
        criteria. Conceptually, equivalent to calling XPENDING and then XCLAIM,
        but provides a more straightforward way to deal with message delivery
        failures via SCAN-like semantics.
        name: name of the stream.
        groupname: name of the consumer group.
        consumername: name of a consumer that claims the message.
        min_idle_time: filter messages that were idle less than this amount of
        milliseconds.
        start_id: filter messages with equal or greater ID.
        count: optional integer, upper limit of the number of entries that the
        command attempts to claim. Set to 100 by default.
        justid: optional boolean, false by default. Return just an array of IDs
        of messages successfully claimed, without returning the actual message

        For more information see https://valkey.io/commands/xautoclaim
        """
        try:
            if int(min_idle_time) < 0:
                raise DataError(
                    "XAUTOCLAIM min_idle_time must be a nonnegative integer"
                )
        except TypeError:
            pass

        kwargs: dict[str, Any] = {}
        pieces: list[Any] = [name, groupname, consumername, min_idle_time, start_id]

        try:
            if int(count) < 0:
                raise DataError("XPENDING count must be a integer >= 0")
            pieces.extend([b"COUNT", count])
        except TypeError:
            pass
        if justid:
            pieces.append(b"JUSTID")
            kwargs["parse_justid"] = True

        return self.execute_command("XAUTOCLAIM", *pieces, **kwargs)

    @overload
    def xclaim(
        self: SyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
        min_idle_time: int,
        message_ids: list[StreamIdT] | tuple[StreamIdT, ...],
        idle: int | None = None,
        time: int | None = None,
        retrycount: int | None = None,
        force: bool = False,
        justid: Literal[False] = False,
    ) -> list[StreamEntryT]: ...

    @overload
    def xclaim(
        self: SyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
        min_idle_time: int,
        message_ids: list[StreamIdT] | tuple[StreamIdT, ...],
        idle: int | None = None,
        time: int | None = None,
        retrycount: int | None = None,
        force: bool = False,
        *,
        justid: Literal[True],
    ) -> list[StringTypeT]: ...

    @overload
    def xclaim(
        self: SyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
        min_idle_time: int,
        message_ids: list[StreamIdT] | tuple[StreamIdT, ...],
        idle: int | None = None,
        time: int | None = None,
        retrycount: int | None = None,
        force: bool = False,
        justid: bool = False,
    ) -> list[StreamEntryT] | list[StringTypeT]: ...

    @overload
    def xclaim(
        self: AsyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
        min_idle_time: int,
        message_ids: list[StreamIdT] | tuple[StreamIdT, ...],
        idle: int | None = None,
        time: int | None = None,
        retrycount: int | None = None,
        force: bool = False,
        justid: Literal[False] = False,
    ) -> Awaitable[list[StreamEntryT]]: ...

    @overload
    def xclaim(
        self: AsyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
        min_idle_time: int,
        message_ids: list[StreamIdT] | tuple[StreamIdT, ...],
        idle: int | None = None,
        time: int | None = None,
        retrycount: int | None = None,
        force: bool = False,
        *,
        justid: Literal[True],
    ) -> Awaitable[list[StringTypeT]]: ...

    @overload
    def xclaim(
        self: AsyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
        min_idle_time: int,
        message_ids: list[StreamIdT] | tuple[StreamIdT, ...],
        idle: int | None = None,
        time: int | None = None,
        retrycount: int | None = None,
        force: bool = False,
        justid: bool = False,
    ) -> Awaitable[list[StreamEntryT] | list[StringTypeT]]: ...

    def xclaim(
        self,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
        min_idle_time: int,
        message_ids: list[StreamIdT] | tuple[StreamIdT, ...],
        idle: int | None = None,
        time: int | None = None,
        retrycount: int | None = None,
        force: bool = False,
        justid: bool = False,
    ) -> (
        list[StreamEntryT]
        | list[StringTypeT]
        | Awaitable[list[StreamEntryT] | list[StringTypeT]]
    ):
        """
        Changes the ownership of a pending message.

        name: name of the stream.

        groupname: name of the consumer group.

        consumername: name of a consumer that claims the message.

        min_idle_time: filter messages that were idle less than this amount of
        milliseconds

        message_ids: non-empty list or tuple of message IDs to claim

        idle: optional. Set the idle time (last time it was delivered) of the
        message in ms

        time: optional integer. This is the same as idle but instead of a
        relative amount of milliseconds, it sets the idle time to a specific
        Unix time (in milliseconds).

        retrycount: optional integer. set the retry counter to the specified
        value. This counter is incremented every time a message is delivered
        again.

        force: optional boolean, false by default. Creates the pending message
        entry in the PEL even if certain specified IDs are not already in the
        PEL assigned to a different client.

        justid: optional boolean, false by default. Return just an array of IDs
        of messages successfully claimed, without returning the actual message

        For more information see https://valkey.io/commands/xclaim
        """
        if not isinstance(min_idle_time, int) or min_idle_time < 0:
            raise DataError("XCLAIM min_idle_time must be a non negative integer")
        if not isinstance(message_ids, (list, tuple)) or not message_ids:
            raise DataError(
                "XCLAIM message_ids must be a non empty list or "
                "tuple of message IDs to claim"
            )

        kwargs: dict[str, Any] = {}
        pieces: list[EncodableT] = [name, groupname, consumername, str(min_idle_time)]
        pieces.extend(list(message_ids))

        if idle is not None:
            if not isinstance(idle, int):
                raise DataError("XCLAIM idle must be an integer")
            pieces.extend((b"IDLE", str(idle)))
        if time is not None:
            if not isinstance(time, int):
                raise DataError("XCLAIM time must be an integer")
            pieces.extend((b"TIME", str(time)))
        if retrycount is not None:
            if not isinstance(retrycount, int):
                raise DataError("XCLAIM retrycount must be an integer")
            pieces.extend((b"RETRYCOUNT", str(retrycount)))

        if force:
            if not isinstance(force, bool):
                raise DataError("XCLAIM force must be a boolean")
            pieces.append(b"FORCE")
        if justid:
            if not isinstance(justid, bool):
                raise DataError("XCLAIM justid must be a boolean")
            pieces.append(b"JUSTID")
            kwargs["parse_justid"] = True
        return self.execute_command("XCLAIM", *pieces, **kwargs)

    @overload
    def xdel(self: SyncClientProtocol, name: KeyT, *ids: StreamIdT) -> int: ...

    @overload
    def xdel(
        self: AsyncClientProtocol, name: KeyT, *ids: StreamIdT
    ) -> Awaitable[int]: ...

    def xdel(self, name: KeyT, *ids: StreamIdT) -> int | Awaitable[int]:
        """
        Deletes one or more messages from a stream.

        Args:
            name: name of the stream.
            *ids: message ids to delete.

        For more information see https://valkey.io/commands/xdel
        """
        return self.execute_command("XDEL", name, *ids)

    @overload
    def xgroup_create(
        self: SyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        id: StreamIdT = "$",
        mkstream: bool = False,
        entries_read: int | None = None,
    ) -> Literal[True]: ...

    @overload
    def xgroup_create(
        self: AsyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        id: StreamIdT = "$",
        mkstream: bool = False,
        entries_read: int | None = None,
    ) -> Awaitable[Literal[True]]: ...

    def xgroup_create(
        self,
        name: KeyT,
        groupname: GroupT,
        id: StreamIdT = "$",
        mkstream: bool = False,
        entries_read: int | None = None,
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Create a new consumer group associated with a stream.
        name: name of the stream.
        groupname: name of the consumer group.
        id: ID of the last item in the stream to consider already delivered.

        For more information see https://valkey.io/commands/xgroup-create
        """
        pieces: list[EncodableT] = ["XGROUP CREATE", name, groupname, id]
        if mkstream:
            pieces.append(b"MKSTREAM")
        if entries_read is not None:
            pieces.extend(["ENTRIESREAD", entries_read])

        return self.execute_command(*pieces)

    @overload
    def xgroup_delconsumer(
        self: SyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
    ) -> int: ...

    @overload
    def xgroup_delconsumer(
        self: AsyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
    ) -> Awaitable[int]: ...

    def xgroup_delconsumer(
        self, name: KeyT, groupname: GroupT, consumername: ConsumerT
    ) -> int | Awaitable[int]:
        """
        Remove a specific consumer from a consumer group.
        Returns the number of pending messages that the consumer had before it
        was deleted.
        name: name of the stream.
        groupname: name of the consumer group.
        consumername: name of consumer to delete

        For more information see https://valkey.io/commands/xgroup-delconsumer
        """
        return self.execute_command("XGROUP DELCONSUMER", name, groupname, consumername)

    @overload
    def xgroup_destroy(
        self: SyncClientProtocol, name: KeyT, groupname: GroupT
    ) -> bool: ...

    @overload
    def xgroup_destroy(
        self: AsyncClientProtocol, name: KeyT, groupname: GroupT
    ) -> Awaitable[bool]: ...

    def xgroup_destroy(self, name: KeyT, groupname: GroupT) -> bool | Awaitable[bool]:
        """
        Destroy a consumer group.
        name: name of the stream.
        groupname: name of the consumer group.

        For more information see https://valkey.io/commands/xgroup-destroy
        """
        return self.execute_command("XGROUP DESTROY", name, groupname)

    # TODO: could use a bool
    @overload
    def xgroup_createconsumer(
        self: SyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
    ) -> Literal[1] | Literal[0]: ...

    @overload
    def xgroup_createconsumer(
        self: AsyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        consumername: ConsumerT,
    ) -> Awaitable[Literal[1] | Literal[0]]: ...

    def xgroup_createconsumer(
        self, name: KeyT, groupname: GroupT, consumername: ConsumerT
    ) -> Literal[1] | Literal[0] | Awaitable[Literal[1] | Literal[0]]:
        """
        Consumers in a consumer group are auto-created every time a new
        consumer name is mentioned by some command.
        They can be explicitly created by using this command.
        name: name of the stream.
        groupname: name of the consumer group.
        consumername: name of consumer to create.

        See: https://valkey.io/commands/xgroup-createconsumer
        """
        return self.execute_command(
            "XGROUP CREATECONSUMER", name, groupname, consumername
        )

    @overload
    def xgroup_setid(
        self: SyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        id: StreamIdT,
        entries_read: int | None = None,
    ) -> Literal[True]: ...

    @overload
    def xgroup_setid(
        self: AsyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        id: StreamIdT,
        entries_read: int | None = None,
    ) -> Awaitable[Literal[True]]: ...

    def xgroup_setid(
        self,
        name: KeyT,
        groupname: GroupT,
        id: StreamIdT,
        entries_read: int | None = None,
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Set the consumer group last delivered ID to something else.
        name: name of the stream.
        groupname: name of the consumer group.
        id: ID of the last item in the stream to consider already delivered.

        For more information see https://valkey.io/commands/xgroup-setid
        """
        pieces = [name, groupname, id]
        if entries_read is not None:
            pieces.extend(["ENTRIESREAD", entries_read])
        return self.execute_command("XGROUP SETID", *pieces)

    @overload
    def xinfo_consumers(
        self: SyncClientProtocol, name: KeyT, groupname: GroupT
    ) -> list[dict[str, StringTypeT | int]]: ...

    @overload
    def xinfo_consumers(
        self: AsyncClientProtocol, name: KeyT, groupname: GroupT
    ) -> Awaitable[list[dict[str, StringTypeT | int]]]: ...

    def xinfo_consumers(
        self, name: KeyT, groupname: GroupT
    ) -> (
        list[dict[str, StringTypeT | int]]
        | Awaitable[list[dict[str, StringTypeT | int]]]
    ):
        """
        Returns general information about the consumers in the group.
        name: name of the stream.
        groupname: name of the consumer group.

        For more information see https://valkey.io/commands/xinfo-consumers
        """
        return self.execute_command("XINFO CONSUMERS", name, groupname)

    @overload
    def xinfo_groups(
        self: SyncClientProtocol, name: KeyT
    ) -> list[dict[str, StringTypeT | int | None]]: ...

    @overload
    def xinfo_groups(
        self: AsyncClientProtocol, name: KeyT
    ) -> Awaitable[list[dict[str, StringTypeT | int | None]]]: ...

    def xinfo_groups(
        self, name: KeyT
    ) -> (
        list[dict[str, StringTypeT | int | None]]
        | Awaitable[list[dict[str, StringTypeT | int | None]]]
    ):
        """
        Returns general information about the consumer groups of the stream.
        name: name of the stream.

        For more information see https://valkey.io/commands/xinfo-groups
        """
        return self.execute_command("XINFO GROUPS", name)

    @overload
    def xinfo_stream(
        self: SyncClientProtocol, name: KeyT, full: bool = False
    ) -> dict[str, Any]: ...

    @overload
    def xinfo_stream(
        self: AsyncClientProtocol, name: KeyT, full: bool = False
    ) -> Awaitable[dict[str, Any]]: ...

    def xinfo_stream(
        self, name: KeyT, full: bool = False
    ) -> dict[str, Any] | Awaitable[dict[str, Any]]:
        """
        Returns general information about the stream.
        name: name of the stream.
        full: optional boolean, false by default. Return full summary

        For more information see https://valkey.io/commands/xinfo-stream
        """
        pieces = [name]
        options: dict[str, bool] = {}
        if full:
            pieces.append(b"FULL")
            options = {"full": full}
        return self.execute_command("XINFO STREAM", *pieces, **options)

    @overload
    def xlen(self: SyncClientProtocol, name: KeyT) -> int: ...

    @overload
    def xlen(self: AsyncClientProtocol, name: KeyT) -> Awaitable[int]: ...

    def xlen(self, name: KeyT) -> int | Awaitable[int]:
        """
        Returns the number of elements in a given stream.

        For more information see https://valkey.io/commands/xlen
        """
        return self.execute_command("XLEN", name, keys=[name])

    @overload
    def xpending(
        self: SyncClientProtocol, name: KeyT, groupname: GroupT
    ) -> XPendingResult: ...

    @overload
    def xpending(
        self: AsyncClientProtocol, name: KeyT, groupname: GroupT
    ) -> Awaitable[XPendingResult]: ...

    def xpending(
        self, name: KeyT, groupname: GroupT
    ) -> XPendingResult | Awaitable[XPendingResult]:
        """
        Returns information about pending messages of a group.
        name: name of the stream.
        groupname: name of the consumer group.

        For more information see https://valkey.io/commands/xpending
        """
        return self.execute_command("XPENDING", name, groupname, keys=[name])

    @overload
    def xpending_range(
        self: SyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        min: None = None,
        max: None = None,
        count: None = None,
        consumername: None = None,
        idle: None = None,
    ) -> XPendingResult: ...

    @overload
    def xpending_range(
        self: SyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        min: StreamIdT,
        max: StreamIdT,
        count: int,
        consumername: ConsumerT | None = None,
        idle: int | None = None,
    ) -> list[XPendingRangeEntry]: ...

    @overload
    def xpending_range(
        self: AsyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        min: None = None,
        max: None = None,
        count: None = None,
        consumername: None = None,
        idle: None = None,
    ) -> Awaitable[XPendingResult]: ...

    @overload
    def xpending_range(
        self: AsyncClientProtocol,
        name: KeyT,
        groupname: GroupT,
        min: StreamIdT,
        max: StreamIdT,
        count: int,
        consumername: ConsumerT | None = None,
        idle: int | None = None,
    ) -> Awaitable[list[XPendingRangeEntry]]: ...

    def xpending_range(
        self,
        name: KeyT,
        groupname: GroupT,
        min: StreamIdT | None = None,
        max: StreamIdT | None = None,
        count: int | None = None,
        consumername: ConsumerT | None = None,
        idle: int | None = None,
    ) -> (
        XPendingResult
        | list[XPendingRangeEntry]
        | Awaitable[XPendingResult]
        | Awaitable[list[XPendingRangeEntry]]
    ):
        """
        Returns information about pending messages, in a range.

        name: name of the stream.
        groupname: name of the consumer group.
        idle: available from  version 6.2. filter entries by their
        idle-time, given in milliseconds (optional).
        min: minimum stream ID.
        max: maximum stream ID.
        count: number of messages to return
        consumername: name of a consumer to filter by (optional).
        """
        if {min, max, count} == {None}:
            if idle is not None or consumername is not None:
                raise DataError(
                    "if XPENDING is provided with idle time"
                    " or consumername, it must be provided"
                    " with min, max and count parameters"
                )
            return self.xpending(name, groupname)  # type: ignore[misc]

        pieces = [name, groupname]
        if min is None or max is None or count is None:
            raise DataError(
                "XPENDING must be provided with min, max "
                "and count parameters, or none of them."
            )
        # idle
        try:
            if int(idle) < 0:
                raise DataError("XPENDING idle must be a integer >= 0")
            pieces.extend(["IDLE", idle])
        except TypeError:
            pass
        # count
        try:
            if int(count) < 0:
                raise DataError("XPENDING count must be a integer >= 0")
            pieces.extend([min, max, count])
        except TypeError:
            pass
        # consumername
        if consumername:
            pieces.append(consumername)

        return self.execute_command("XPENDING", *pieces, parse_detail=True)

    @overload
    def xrange(
        self: SyncClientProtocol,
        name: KeyT,
        min: StreamIdT = "-",
        max: StreamIdT = "+",
        count: int | None = None,
    ) -> list[StreamEntryT]: ...

    @overload
    def xrange(
        self: AsyncClientProtocol,
        name: KeyT,
        min: StreamIdT = "-",
        max: StreamIdT = "+",
        count: int | None = None,
    ) -> Awaitable[list[StreamEntryT]]: ...

    def xrange(
        self,
        name: KeyT,
        min: StreamIdT = "-",
        max: StreamIdT = "+",
        count: int | None = None,
    ) -> list[StreamEntryT] | Awaitable[list[StreamEntryT]]:
        """
        Read stream values within an interval.

        name: name of the stream.

        start: first stream ID. defaults to '-',
               meaning the earliest available.

        finish: last stream ID. defaults to '+',
                meaning the latest available.

        count: if set, only return this many items, beginning with the
               earliest available.

        For more information see https://valkey.io/commands/xrange
        """
        pieces = [min, max]
        if count is not None:
            if not isinstance(count, int) or count < 1:
                raise DataError("XRANGE count must be a positive integer")
            pieces.append(b"COUNT")
            pieces.append(str(count))

        return self.execute_command("XRANGE", name, *pieces, keys=[name])

    @overload
    def xread(
        self: SyncClientProtocol,
        streams: Mapping[AnyKeyT, StreamIdT],
        count: int | None = None,
        block: int | None = None,
    ) -> StreamReadResp2T | StreamReadResp3T: ...

    @overload
    def xread(
        self: AsyncClientProtocol,
        streams: Mapping[AnyKeyT, StreamIdT],
        count: int | None = None,
        block: int | None = None,
    ) -> Awaitable[StreamReadResp2T | StreamReadResp3T]: ...

    def xread(
        self,
        streams: Mapping[AnyKeyT, StreamIdT],
        count: int | None = None,
        block: int | None = None,
    ) -> (
        StreamReadResp2T
        | StreamReadResp3T
        | Awaitable[StreamReadResp2T | StreamReadResp3T]
    ):
        """
        Block and monitor multiple streams for new data.

        streams: a dict of stream names to stream IDs, where
                   IDs indicate the last ID already seen.

        count: if set, only return this many items, beginning with the
               earliest available.

        block: number of milliseconds to wait, if nothing already present.

        For more information see https://valkey.io/commands/xread
        """
        pieces: list[Any] = []
        if block is not None:
            if not isinstance(block, int) or block < 0:
                raise DataError("XREAD block must be a non-negative integer")
            pieces.append(b"BLOCK")
            pieces.append(str(block))
        if count is not None:
            if not isinstance(count, int) or count < 1:
                raise DataError("XREAD count must be a positive integer")
            pieces.append(b"COUNT")
            pieces.append(str(count))
        if not isinstance(streams, dict) or len(streams) == 0:
            raise DataError("XREAD streams must be a non empty dict")
        pieces.append(b"STREAMS")
        keys, values = zip(*streams.items())
        pieces.extend(keys)
        pieces.extend(values)
        return self.execute_command("XREAD", *pieces, keys=keys)

    @overload
    def xreadgroup(
        self: SyncClientProtocol,
        groupname: GroupT,
        consumername: ConsumerT,
        streams: Mapping[AnyKeyT, StreamIdT],
        count: int | None = None,
        block: int | None = None,
        noack: bool = False,
    ) -> StreamReadResp2T | StreamReadResp3T: ...

    @overload
    def xreadgroup(
        self: AsyncClientProtocol,
        groupname: GroupT,
        consumername: ConsumerT,
        streams: Mapping[AnyKeyT, StreamIdT],
        count: int | None = None,
        block: int | None = None,
        noack: bool = False,
    ) -> Awaitable[StreamReadResp2T | StreamReadResp3T]: ...

    def xreadgroup(
        self,
        groupname: GroupT,
        consumername: ConsumerT,
        streams: Mapping[AnyKeyT, StreamIdT],
        count: int | None = None,
        block: int | None = None,
        noack: bool = False,
    ) -> (
        StreamReadResp2T
        | StreamReadResp3T
        | Awaitable[StreamReadResp2T | StreamReadResp3T]
    ):
        """
        Read from a stream via a consumer group.

        groupname: name of the consumer group.

        consumername: name of the requesting consumer.

        streams: a dict of stream names to stream IDs, where
               IDs indicate the last ID already seen.

        count: if set, only return this many items, beginning with the
               earliest available.

        block: number of milliseconds to wait, if nothing already present.
        noack: do not add messages to the PEL

        For more information see https://valkey.io/commands/xreadgroup
        """
        pieces: list[EncodableT] = [b"GROUP", groupname, consumername]
        if count is not None:
            if not isinstance(count, int) or count < 1:
                raise DataError("XREADGROUP count must be a positive integer")
            pieces.append(b"COUNT")
            pieces.append(str(count))
        if block is not None:
            if not isinstance(block, int) or block < 0:
                raise DataError("XREADGROUP block must be a non-negative integer")
            pieces.append(b"BLOCK")
            pieces.append(str(block))
        if noack:
            pieces.append(b"NOACK")
        if not isinstance(streams, dict) or len(streams) == 0:
            raise DataError("XREADGROUP streams must be a non empty dict")
        pieces.append(b"STREAMS")
        pieces.extend(streams.keys())
        pieces.extend(streams.values())
        return self.execute_command("XREADGROUP", *pieces)

    @overload
    def xrevrange(
        self: SyncClientProtocol,
        name: KeyT,
        max: StreamIdT = "+",
        min: StreamIdT = "-",
        count: int | None = None,
    ) -> list[StreamEntryT]: ...

    @overload
    def xrevrange(
        self: AsyncClientProtocol,
        name: KeyT,
        max: StreamIdT = "+",
        min: StreamIdT = "-",
        count: int | None = None,
    ) -> Awaitable[list[StreamEntryT]]: ...

    def xrevrange(
        self,
        name: KeyT,
        max: StreamIdT = "+",
        min: StreamIdT = "-",
        count: int | None = None,
    ) -> list[StreamEntryT] | Awaitable[list[StreamEntryT]]:
        """
        Read stream values within an interval, in reverse order.

        name: name of the stream

        start: first stream ID. defaults to '+',
               meaning the latest available.

        finish: last stream ID. defaults to '-',
                meaning the earliest available.

        count: if set, only return this many items, beginning with the
               latest available.

        For more information see https://valkey.io/commands/xrevrange
        """
        pieces: list[EncodableT] = [max, min]
        if count is not None:
            if not isinstance(count, int) or count < 1:
                raise DataError("XREVRANGE count must be a positive integer")
            pieces.append(b"COUNT")
            pieces.append(str(count))

        return self.execute_command("XREVRANGE", name, *pieces, keys=[name])

    @overload
    def xtrim(
        self: SyncClientProtocol,
        name: KeyT,
        maxlen: int | None = None,
        approximate: bool = True,
        minid: StreamIdT | None = None,
        limit: int | None = None,
    ) -> int: ...

    @overload
    def xtrim(
        self: AsyncClientProtocol,
        name: KeyT,
        maxlen: int | None = None,
        approximate: bool = True,
        minid: StreamIdT | None = None,
        limit: int | None = None,
    ) -> Awaitable[int]: ...

    def xtrim(
        self,
        name: KeyT,
        maxlen: int | None = None,
        approximate: bool = True,
        minid: StreamIdT | None = None,
        limit: int | None = None,
    ) -> int | Awaitable[int]:
        """
        Trims old messages from a stream.
        name: name of the stream.
        maxlen: truncate old stream messages beyond this size
        Can't be specified with minid.
        approximate: actual stream length may be slightly more than maxlen
        minid: the minimum id in the stream to query
        Can't be specified with maxlen.
        limit: specifies the maximum number of entries to retrieve

        For more information see https://valkey.io/commands/xtrim
        """
        pieces: list[EncodableT] = []
        if maxlen is not None and minid is not None:
            raise DataError("Only one of ``maxlen`` or ``minid`` may be specified")

        if maxlen is None and minid is None:
            raise DataError("One of ``maxlen`` or ``minid`` must be specified")

        if maxlen is not None:
            pieces.append(b"MAXLEN")
        if minid is not None:
            pieces.append(b"MINID")
        if approximate:
            pieces.append(b"~")
        if maxlen is not None:
            pieces.append(maxlen)
        if minid is not None:
            pieces.append(minid)
        if limit is not None:
            pieces.append(b"LIMIT")
            pieces.append(limit)

        return self.execute_command("XTRIM", name, *pieces)


AsyncStreamCommands = StreamCommands


class SortedSetCommands(CommandsProtocol):
    """
    Valkey commands for Sorted Sets data type.
    see: https://valkey.io/topics/data-types-intro#valkey-sorted-sets
    """

    @overload
    def zadd(
        self: SyncClientProtocol,
        name: KeyT,
        mapping: Mapping[AnyKeyT, EncodableT],
        nx: bool = False,
        xx: bool = False,
        ch: bool = False,
        incr: Literal[False] = False,
        gt: bool = False,
        lt: bool = False,
    ) -> int: ...

    @overload
    def zadd(
        self: AsyncClientProtocol,
        name: KeyT,
        mapping: Mapping[AnyKeyT, EncodableT],
        nx: bool = False,
        xx: bool = False,
        ch: bool = False,
        incr: Literal[False] = False,
        gt: bool = False,
        lt: bool = False,
    ) -> Awaitable[int]: ...

    @overload
    def zadd(
        self: SyncClientProtocol,
        name: KeyT,
        mapping: Mapping[AnyKeyT, EncodableT],
        nx: bool = False,
        xx: bool = False,
        ch: bool = False,
        incr: Literal[True] = True,
        gt: bool = False,
        lt: bool = False,
    ) -> float | None: ...

    @overload
    def zadd(
        self: AsyncClientProtocol,
        name: KeyT,
        mapping: Mapping[AnyKeyT, EncodableT],
        nx: bool = False,
        xx: bool = False,
        ch: bool = False,
        incr: Literal[True] = True,
        gt: bool = False,
        lt: bool = False,
    ) -> Awaitable[float | None]: ...

    @overload
    def zadd(
        self: SyncClientProtocol,
        name: KeyT,
        mapping: Mapping[AnyKeyT, EncodableT],
        nx: bool = False,
        xx: bool = False,
        ch: bool = False,
        incr: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> int | float | None: ...

    @overload
    def zadd(
        self: AsyncClientProtocol,
        name: KeyT,
        mapping: Mapping[AnyKeyT, EncodableT],
        nx: bool = False,
        xx: bool = False,
        ch: bool = False,
        incr: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> Awaitable[int | float | None]: ...

    def zadd(
        self,
        name: KeyT,
        mapping: Mapping[AnyKeyT, EncodableT],
        nx: bool = False,
        xx: bool = False,
        ch: bool = False,
        incr: bool = False,
        gt: bool = False,
        lt: bool = False,
    ) -> int | float | None | Awaitable[int | float | None]:
        """
        Set any number of element-name, score pairs to the key ``name``. Pairs
        are specified as a dict of element-names keys to score values.

        ``nx`` forces ZADD to only create new elements and not to update
        scores for elements that already exist.

        ``xx`` forces ZADD to only update scores of elements that already
        exist. New elements will not be added.

        ``ch`` modifies the return value to be the numbers of elements changed.
        Changed elements include new elements that were added and elements
        whose scores changed.

        ``incr`` modifies ZADD to behave like ZINCRBY. In this mode only a
        single element/score pair can be specified and the score is the amount
        the existing score will be incremented by. When using this mode the
        return value of ZADD will be the new score of the element.

        ``LT`` Only update existing elements if the new score is less than
        the current score. This flag doesn't prevent adding new elements.

        ``GT`` Only update existing elements if the new score is greater than
        the current score. This flag doesn't prevent adding new elements.

        The return value of ZADD varies based on the mode specified. With no
        options, ZADD returns the number of new elements added to the sorted
        set.

        ``NX``, ``LT``, and ``GT`` are mutually exclusive options.

        See: https://valkey.io/commands/zadd
        """
        if not mapping:
            raise DataError("ZADD requires at least one element/score pair")
        if nx and xx:
            raise DataError("ZADD allows either 'nx' or 'xx', not both")
        if gt and lt:
            raise DataError("ZADD allows either 'gt' or 'lt', not both")
        if incr and len(mapping) != 1:
            raise DataError(
                "ZADD option 'incr' only works when passing a single element/score pair"
            )
        if nx and (gt or lt):
            raise DataError("Only one of 'nx', 'lt', or 'gr' may be defined.")

        pieces: list[EncodableT] = []
        options = {}
        if nx:
            pieces.append(b"NX")
        if xx:
            pieces.append(b"XX")
        if ch:
            pieces.append(b"CH")
        if incr:
            pieces.append(b"INCR")
            options["as_score"] = True
        if gt:
            pieces.append(b"GT")
        if lt:
            pieces.append(b"LT")
        for pair in mapping.items():
            pieces.append(pair[1])
            pieces.append(pair[0])
        return self.execute_command("ZADD", name, *pieces, **options)

    @overload
    def zcard(self: SyncClientProtocol, name: KeyT) -> int: ...

    @overload
    def zcard(self: AsyncClientProtocol, name: KeyT) -> Awaitable[int]: ...

    def zcard(self, name: KeyT) -> int | Awaitable[int]:
        """
        Return the number of elements in the sorted set ``name``

        For more information see https://valkey.io/commands/zcard
        """
        return self.execute_command("ZCARD", name, keys=[name])

    @overload
    def zcount(
        self: SyncClientProtocol, name: KeyT, min: ZScoreBoundT, max: ZScoreBoundT
    ) -> int: ...

    @overload
    def zcount(
        self: AsyncClientProtocol, name: KeyT, min: ZScoreBoundT, max: ZScoreBoundT
    ) -> Awaitable[int]: ...

    def zcount(
        self, name: KeyT, min: ZScoreBoundT, max: ZScoreBoundT
    ) -> int | Awaitable[int]:
        """
        Returns the number of elements in the sorted set at key ``name`` with
        a score between ``min`` and ``max``.

        For more information see https://valkey.io/commands/zcount
        """
        return self.execute_command("ZCOUNT", name, min, max, keys=[name])

    @overload
    def zdiff(
        self: SyncClientProtocol,
        keys: KeysT,
        withscores: Literal[False] = False,
    ) -> list[StringTypeT]: ...

    @overload
    def zdiff(
        self: AsyncClientProtocol,
        keys: KeysT,
        withscores: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT]]: ...

    @overload
    def zdiff(
        self: SyncClientProtocol,
        keys: KeysT,
        withscores: Literal[True],
    ) -> ZSetWithScoresRawT: ...

    @overload
    def zdiff(
        self: AsyncClientProtocol,
        keys: KeysT,
        withscores: Literal[True],
    ) -> Awaitable[ZSetWithScoresRawT]: ...

    @overload
    def zdiff(
        self: SyncClientProtocol,
        keys: KeysT,
        withscores: bool = False,
    ) -> list[StringTypeT] | ZSetWithScoresRawT: ...

    @overload
    def zdiff(
        self: AsyncClientProtocol,
        keys: KeysT,
        withscores: bool = False,
    ) -> Awaitable[list[StringTypeT] | ZSetWithScoresRawT]: ...

    def zdiff(
        self, keys: KeysT, withscores: bool = False
    ) -> (
        list[StringTypeT]
        | ZSetWithScoresRawT
        | Awaitable[list[StringTypeT] | ZSetWithScoresRawT]
    ):
        """
        Returns the difference between the first and all successive input
        sorted sets provided in ``keys``.

        For more information see https://valkey.io/commands/zdiff
        """
        pieces = [len(keys), *keys]
        if withscores:
            pieces.append("WITHSCORES")
        return self.execute_command("ZDIFF", *pieces, keys=keys)

    @overload
    def zdiffstore(self: SyncClientProtocol, dest: KeyT, keys: KeysT) -> int: ...

    @overload
    def zdiffstore(
        self: AsyncClientProtocol, dest: KeyT, keys: KeysT
    ) -> Awaitable[int]: ...

    def zdiffstore(self, dest: KeyT, keys: KeysT) -> int | Awaitable[int]:
        """
        Computes the difference between the first and all successive input
        sorted sets provided in ``keys`` and stores the result in ``dest``.

        For more information see https://valkey.io/commands/zdiffstore
        """
        pieces = [len(keys), *keys]
        return self.execute_command("ZDIFFSTORE", dest, *pieces)

    @overload
    def zincrby(
        self: SyncClientProtocol, name: KeyT, amount: float, value: EncodableT
    ) -> float: ...

    @overload
    def zincrby(
        self: AsyncClientProtocol, name: KeyT, amount: float, value: EncodableT
    ) -> Awaitable[float]: ...

    def zincrby(
        self, name: KeyT, amount: float, value: EncodableT
    ) -> float | Awaitable[float]:
        """
        Increment the score of ``value`` in sorted set ``name`` by ``amount``

        For more information see https://valkey.io/commands/zincrby
        """
        return self.execute_command("ZINCRBY", name, amount, value)

    @overload
    def zinter(
        self: SyncClientProtocol,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        withscores: Literal[False] = False,
    ) -> list[StringTypeT]: ...

    @overload
    def zinter(
        self: AsyncClientProtocol,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        withscores: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT]]: ...

    @overload
    def zinter(
        self: SyncClientProtocol,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        *,
        withscores: Literal[True],
    ) -> ZSetScorePairsT: ...

    @overload
    def zinter(
        self: AsyncClientProtocol,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        *,
        withscores: Literal[True],
    ) -> Awaitable[ZSetScorePairsT]: ...

    @overload
    def zinter(
        self: SyncClientProtocol,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        withscores: bool = False,
    ) -> list[StringTypeT] | ZSetScorePairsT: ...

    @overload
    def zinter(
        self: AsyncClientProtocol,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        withscores: bool = False,
    ) -> Awaitable[list[StringTypeT] | ZSetScorePairsT]: ...

    def zinter(
        self,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        withscores: bool = False,
    ) -> (
        list[StringTypeT]
        | ZSetScorePairsT
        | Awaitable[list[StringTypeT] | ZSetScorePairsT]
    ):
        """
        Return the intersect of multiple sorted sets specified by ``keys``.
        With the ``aggregate`` option, it is possible to specify how the
        results of the union are aggregated. This option defaults to SUM,
        where the score of an element is summed across the inputs where it
        exists. When this option is set to either MIN or MAX, the resulting
        set will contain the minimum or maximum score of an element across
        the inputs where it exists.

        For more information see https://valkey.io/commands/zinter
        """
        return self._zaggregate("ZINTER", None, keys, aggregate, withscores=withscores)

    @overload
    def zinterstore(
        self: SyncClientProtocol,
        dest: KeyT,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
    ) -> int: ...

    @overload
    def zinterstore(
        self: AsyncClientProtocol,
        dest: KeyT,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
    ) -> Awaitable[int]: ...

    def zinterstore(
        self,
        dest: KeyT,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
    ) -> int | Awaitable[int]:
        """
        Intersect multiple sorted sets specified by ``keys`` into a new
        sorted set, ``dest``. Scores in the destination will be aggregated
        based on the ``aggregate``. This option defaults to SUM, where the
        score of an element is summed across the inputs where it exists.
        When this option is set to either MIN or MAX, the resulting set will
        contain the minimum or maximum score of an element across the inputs
        where it exists.

        For more information see https://valkey.io/commands/zinterstore
        """
        return self._zaggregate("ZINTERSTORE", dest, keys, aggregate)

    @overload
    def zintercard(
        self: SyncClientProtocol, numkeys: int, keys: Sequence[KeyT], limit: int = 0
    ) -> int: ...

    @overload
    def zintercard(
        self: AsyncClientProtocol, numkeys: int, keys: Sequence[KeyT], limit: int = 0
    ) -> Awaitable[int]: ...

    def zintercard(
        self, numkeys: int, keys: Sequence[KeyT], limit: int = 0
    ) -> int | Awaitable[int]:
        """
        Return the cardinality of the intersect of multiple sorted sets
        specified by ``keys``.
        When LIMIT provided (defaults to 0 and means unlimited), if the intersection
        cardinality reaches limit partway through the computation, the algorithm will
        exit and yield limit as the cardinality

        For more information see https://valkey.io/commands/zintercard
        """
        args = [numkeys, *keys, "LIMIT", limit]
        return self.execute_command("ZINTERCARD", *args, keys=keys)

    @overload
    def zlexcount(
        self: SyncClientProtocol, name: KeyT, min: EncodableT, max: EncodableT
    ) -> int: ...

    @overload
    def zlexcount(
        self: AsyncClientProtocol, name: KeyT, min: EncodableT, max: EncodableT
    ) -> Awaitable[int]: ...

    def zlexcount(
        self, name: KeyT, min: EncodableT, max: EncodableT
    ) -> int | Awaitable[int]:
        """
        Return the number of items in the sorted set ``name`` between the
        lexicographical range ``min`` and ``max``.

        For more information see https://valkey.io/commands/zlexcount
        """
        return self.execute_command("ZLEXCOUNT", name, min, max, keys=[name])

    @overload
    def zpopmax(
        self: SyncClientProtocol, name: KeyT, count: None = None
    ) -> ZPopResultT: ...

    @overload
    def zpopmax(
        self: AsyncClientProtocol, name: KeyT, count: None = None
    ) -> Awaitable[ZPopResultT]: ...

    @overload
    def zpopmax(
        self: SyncClientProtocol, name: KeyT, count: int
    ) -> ZSetScorePairsT: ...

    @overload
    def zpopmax(
        self: AsyncClientProtocol, name: KeyT, count: int
    ) -> Awaitable[ZSetScorePairsT]: ...

    @overload
    def zpopmax(
        self: SyncClientProtocol, name: KeyT, count: int | None = None
    ) -> ZPopResultT | ZSetScorePairsT: ...

    @overload
    def zpopmax(
        self: AsyncClientProtocol, name: KeyT, count: int | None = None
    ) -> Awaitable[ZPopResultT | ZSetScorePairsT]: ...

    def zpopmax(
        self, name: KeyT, count: int | None = None
    ) -> ZPopResultT | ZSetScorePairsT | Awaitable[ZPopResultT | ZSetScorePairsT]:
        """
        Remove and return up to ``count`` members with the highest scores
        from the sorted set ``name``.

        For more information see https://valkey.io/commands/zpopmax
        """
        args = (count is not None) and [count] or []
        options = {"withscores": True}
        return self.execute_command("ZPOPMAX", name, *args, **options)

    @overload
    def zpopmin(
        self: SyncClientProtocol, name: KeyT, count: None = None
    ) -> ZPopResultT: ...

    @overload
    def zpopmin(
        self: AsyncClientProtocol, name: KeyT, count: None = None
    ) -> Awaitable[ZPopResultT]: ...

    @overload
    def zpopmin(
        self: SyncClientProtocol, name: KeyT, count: int
    ) -> ZSetScorePairsT: ...

    @overload
    def zpopmin(
        self: AsyncClientProtocol, name: KeyT, count: int
    ) -> Awaitable[ZSetScorePairsT]: ...

    @overload
    def zpopmin(
        self: SyncClientProtocol, name: KeyT, count: int | None = None
    ) -> ZPopResultT | ZSetScorePairsT: ...

    @overload
    def zpopmin(
        self: AsyncClientProtocol, name: KeyT, count: int | None = None
    ) -> Awaitable[ZPopResultT | ZSetScorePairsT]: ...

    def zpopmin(
        self, name: KeyT, count: int | None = None
    ) -> ZPopResultT | ZSetScorePairsT | Awaitable[ZPopResultT | ZSetScorePairsT]:
        """
        Remove and return up to ``count`` members with the lowest scores
        from the sorted set ``name``.

        For more information see https://valkey.io/commands/zpopmin
        """
        args = (count is not None) and [count] or []
        options = {"withscores": True}
        return self.execute_command("ZPOPMIN", name, *args, **options)

    @overload
    def zrandmember(
        self: SyncClientProtocol, key: KeyT, count: None = None
    ) -> StringTypeT | None: ...

    @overload
    def zrandmember(
        self: AsyncClientProtocol, key: KeyT, count: None = None
    ) -> Awaitable[StringTypeT | None]: ...

    @overload
    def zrandmember(
        self: SyncClientProtocol,
        key: KeyT,
        count: int,
        withscores: Literal[False] = False,
    ) -> list[StringTypeT]: ...

    @overload
    def zrandmember(
        self: AsyncClientProtocol,
        key: KeyT,
        count: int,
        withscores: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT]]: ...

    @overload
    def zrandmember(
        self: SyncClientProtocol,
        key: KeyT,
        count: int,
        withscores: Literal[True],
    ) -> ZSetWithScoresRawT: ...

    @overload
    def zrandmember(
        self: AsyncClientProtocol,
        key: KeyT,
        count: int,
        withscores: Literal[True],
    ) -> Awaitable[ZSetWithScoresRawT]: ...

    @overload
    def zrandmember(
        self: SyncClientProtocol,
        key: KeyT,
        count: int,
        withscores: bool = False,
    ) -> list[StringTypeT] | ZSetWithScoresRawT: ...

    @overload
    def zrandmember(
        self: AsyncClientProtocol,
        key: KeyT,
        count: int,
        withscores: bool = False,
    ) -> Awaitable[list[StringTypeT] | ZSetWithScoresRawT]: ...

    def zrandmember(
        self, key: KeyT, count: int | None = None, withscores: bool = False
    ) -> (
        StringTypeT
        | None
        | list[StringTypeT]
        | ZSetWithScoresRawT
        | Awaitable[StringTypeT | None | list[StringTypeT] | ZSetWithScoresRawT]
    ):
        """
        Return a random element from the sorted set value stored at key.

        ``count`` if the argument is positive, return an array of distinct
        fields. If called with a negative count, the behavior changes and
        the command is allowed to return the same field multiple times.
        In this case, the number of returned fields is the absolute value
        of the specified count.

        ``withscores`` The optional WITHSCORES modifier changes the reply so it
        includes the respective scores of the randomly selected elements from
        the sorted set.

        For more information see https://valkey.io/commands/zrandmember
        """
        params: list[int | str] = []
        if count is not None:
            params.append(count)
        if withscores:
            params.append("WITHSCORES")

        return self.execute_command("ZRANDMEMBER", key, *params)

    @overload
    def bzpopmax(
        self: SyncClientProtocol,
        keys: KeysT,
        timeout: Literal[0],
    ) -> BZPopResultT: ...

    @overload
    def bzpopmax(
        self: AsyncClientProtocol,
        keys: KeysT,
        timeout: Literal[0],
    ) -> Awaitable[BZPopResultT]: ...

    @overload
    def bzpopmax(
        self: SyncClientProtocol,
        keys: KeysT,
        timeout: TimeoutSecT = 0,
    ) -> BZPopResultT | None: ...

    @overload
    def bzpopmax(
        self: AsyncClientProtocol,
        keys: KeysT,
        timeout: TimeoutSecT = 0,
    ) -> Awaitable[BZPopResultT | None]: ...

    def bzpopmax(
        self, keys: KeysT, timeout: TimeoutSecT = 0
    ) -> BZPopResultT | None | Awaitable[BZPopResultT | None]:
        """
        ZPOPMAX a value off of the first non-empty sorted set
        named in the ``keys`` list.

        If none of the sorted sets in ``keys`` has a value to ZPOPMAX,
        then block for ``timeout`` seconds, or until a member gets added
        to one of the sorted sets.

        If timeout is 0, then block indefinitely.

        For more information see https://valkey.io/commands/bzpopmax
        """
        if timeout is None:
            timeout = 0
        args = list_or_args(keys, None)
        args.append(timeout)
        return self.execute_command("BZPOPMAX", *args)

    @overload
    def bzpopmin(
        self: SyncClientProtocol,
        keys: KeysT,
        timeout: Literal[0],
    ) -> BZPopResultT: ...

    @overload
    def bzpopmin(
        self: AsyncClientProtocol,
        keys: KeysT,
        timeout: Literal[0],
    ) -> Awaitable[BZPopResultT]: ...

    @overload
    def bzpopmin(
        self: SyncClientProtocol,
        keys: KeysT,
        timeout: TimeoutSecT = 0,
    ) -> BZPopResultT | None: ...

    @overload
    def bzpopmin(
        self: AsyncClientProtocol,
        keys: KeysT,
        timeout: TimeoutSecT = 0,
    ) -> Awaitable[BZPopResultT | None]: ...

    def bzpopmin(
        self, keys: KeysT, timeout: TimeoutSecT = 0
    ) -> BZPopResultT | None | Awaitable[BZPopResultT | None]:
        """
        ZPOPMIN a value off of the first non-empty sorted set
        named in the ``keys`` list.

        If none of the sorted sets in ``keys`` has a value to ZPOPMIN,
        then block for ``timeout`` seconds, or until a member gets added
        to one of the sorted sets.

        If timeout is 0, then block indefinitely.

        For more information see https://valkey.io/commands/bzpopmin
        """
        if timeout is None:
            timeout = 0
        args: Sequence[EncodableT] = list_or_args(keys, None)
        args.append(timeout)
        return self.execute_command("BZPOPMIN", *args)

    # TODO: zmpop could use a tuple as a return type
    @overload
    def zmpop(
        self: SyncClientProtocol,
        num_keys: int,
        keys: Sequence[KeyT],
        min: bool = False,
        max: bool = False,
        count: int = 1,
    ) -> ZMPopResultT | None: ...

    @overload
    def zmpop(
        self: AsyncClientProtocol,
        num_keys: int,
        keys: Sequence[KeyT],
        min: bool = False,
        max: bool = False,
        count: int = 1,
    ) -> Awaitable[ZMPopResultT | None]: ...

    def zmpop(
        self,
        num_keys: int,
        keys: Sequence[KeyT],
        min: bool = False,
        max: bool = False,
        count: int = 1,
    ) -> ZMPopResultT | None | Awaitable[ZMPopResultT | None]:
        """
        Pop ``count`` values (default 1) off of the first non-empty sorted set
        named in the ``keys`` list.
        For more information see https://valkey.io/commands/zmpop
        """
        args: list[int | KeyT] = [num_keys] + list(keys)
        if (min and max) or (not min and not max):
            raise DataError
        elif min:
            args.append("MIN")
        else:
            args.append("MAX")
        if count != 1:
            args.extend(["COUNT", count])

        return self.execute_command("ZMPOP", *args)

    # TODO: bzmpop could use a tuple as a return type
    @overload
    def bzmpop(
        self: SyncClientProtocol,
        timeout: float,
        numkeys: int,
        keys: Sequence[KeyT],
        min: bool = False,
        max: bool = False,
        count: int = 1,
    ) -> ZMPopResultT | None: ...

    @overload
    def bzmpop(
        self: AsyncClientProtocol,
        timeout: float,
        numkeys: int,
        keys: Sequence[KeyT],
        min: bool = False,
        max: bool = False,
        count: int = 1,
    ) -> Awaitable[ZMPopResultT | None]: ...

    def bzmpop(
        self,
        timeout: float,
        numkeys: int,
        keys: Sequence[KeyT],
        min: bool = False,
        max: bool = False,
        count: int = 1,
    ) -> ZMPopResultT | None | Awaitable[ZMPopResultT | None]:
        """
        Pop ``count`` values (default 1) off of the first non-empty sorted set
        named in the ``keys`` list.

        If none of the sorted sets in ``keys`` has a value to pop,
        then block for ``timeout`` seconds, or until a member gets added
        to one of the sorted sets.

        If timeout is 0, then block indefinitely.

        For more information see https://valkey.io/commands/bzmpop
        """
        args: list[float | int | KeyT] = [timeout, numkeys, *keys]
        if (min and max) or (not min and not max):
            raise DataError("Either min or max, but not both must be set")
        elif min:
            args.append("MIN")
        else:
            args.append("MAX")
        args.extend(["COUNT", count])

        return self.execute_command("BZMPOP", *args)

    def _zrange(
        self,
        command: str,
        dest: KeyT | None,
        name: KeyT,
        start: int,
        end: int,
        desc: bool = False,
        byscore: bool = False,
        bylex: bool = False,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] | None = float,
        offset: int | None = None,
        num: int | None = None,
        *,
        xx: bool = False,
    ) -> ResponseT:
        if byscore and bylex:
            raise DataError("``byscore`` and ``bylex`` cannot be specified together.")
        if (offset is not None and num is None) or (num is not None and offset is None):
            raise DataError("``offset`` and ``num`` must both be specified.")
        if bylex and withscores:
            raise DataError(
                "``withscores`` not supported in combination with ``bylex``."
            )
        pieces: list[Any] = [command]
        if dest:
            pieces.append(dest)
        pieces.extend([name, start, end])
        if byscore:
            pieces.append("BYSCORE")
        if bylex:
            pieces.append("BYLEX")
        if desc:
            pieces.append("REV")
        if offset is not None and num is not None:
            pieces.extend(["LIMIT", offset, num])
        if withscores:
            pieces.append("WITHSCORES")
        if xx:
            pieces.append("XX")
        options: dict[str, Any] = {
            "withscores": withscores,
            "score_cast_func": score_cast_func,
        }
        options["keys"] = [name]
        return self.execute_command(*pieces, **options)

    @overload
    def zrange(
        self: SyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        desc: bool = False,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        byscore: bool = False,
        bylex: bool = False,
        offset: int | None = None,
        num: int | None = None,
        *,
        xx: Literal[False] = False,
    ) -> list[StringTypeT]: ...

    @overload
    def zrange(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        desc: bool = False,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        byscore: bool = False,
        bylex: bool = False,
        offset: int | None = None,
        num: int | None = None,
        *,
        xx: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT]]: ...

    @overload
    def zrange(
        self: SyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        desc: bool = False,
        *,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        byscore: bool = False,
        bylex: bool = False,
        offset: int | None = None,
        num: int | None = None,
        xx: Literal[False] = False,
    ) -> ZSetScorePairsT: ...

    @overload
    def zrange(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        desc: bool = False,
        *,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        byscore: bool = False,
        bylex: bool = False,
        offset: int | None = None,
        num: int | None = None,
        xx: Literal[False] = False,
    ) -> Awaitable[ZSetScorePairsT]: ...

    @overload
    def zrange(
        self: SyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        desc: bool = False,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        byscore: bool = False,
        bylex: bool = False,
        offset: int | None = None,
        num: int | None = None,
        *,
        xx: Literal[False] = False,
    ) -> list[StringTypeT] | ZSetScorePairsT: ...

    @overload
    def zrange(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        desc: bool = False,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        byscore: bool = False,
        bylex: bool = False,
        offset: int | None = None,
        num: int | None = None,
        *,
        xx: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT] | ZSetScorePairsT]: ...

    @overload
    def zrange(
        self: SyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        desc: bool = False,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        byscore: bool = False,
        bylex: bool = False,
        offset: int | None = None,
        num: int | None = None,
        *,
        xx: bool,
    ) -> list[StringTypeT] | None: ...

    @overload
    def zrange(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        desc: bool = False,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        byscore: bool = False,
        bylex: bool = False,
        offset: int | None = None,
        num: int | None = None,
        *,
        xx: bool,
    ) -> Awaitable[list[StringTypeT] | None]: ...

    @overload
    def zrange(
        self: SyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        desc: bool = False,
        *,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        byscore: bool = False,
        bylex: bool = False,
        offset: int | None = None,
        num: int | None = None,
        xx: bool,
    ) -> ZSetScorePairsT | None: ...

    @overload
    def zrange(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        desc: bool = False,
        *,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        byscore: bool = False,
        bylex: bool = False,
        offset: int | None = None,
        num: int | None = None,
        xx: bool,
    ) -> Awaitable[ZSetScorePairsT | None]: ...

    @overload
    def zrange(
        self: SyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        desc: bool = False,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        byscore: bool = False,
        bylex: bool = False,
        offset: int | None = None,
        num: int | None = None,
        *,
        xx: bool,
    ) -> list[StringTypeT] | ZSetScorePairsT | None: ...

    @overload
    def zrange(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        desc: bool = False,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        byscore: bool = False,
        bylex: bool = False,
        offset: int | None = None,
        num: int | None = None,
        *,
        xx: bool,
    ) -> Awaitable[list[StringTypeT] | ZSetScorePairsT | None]: ...

    def zrange(
        self,
        name: KeyT,
        start: int,
        end: int,
        desc: bool = False,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        byscore: bool = False,
        bylex: bool = False,
        offset: int | None = None,
        num: int | None = None,
        *,
        xx: bool = False,
    ) -> (
        list[StringTypeT]
        | ZSetScorePairsT
        | None
        | Awaitable[list[StringTypeT] | ZSetScorePairsT | None]
    ):
        """
        Return a range of values from sorted set ``name`` between
        ``start`` and ``end`` sorted in ascending order.

        ``start`` and ``end`` can be negative, indicating the end of the range.

        ``desc`` a boolean indicating whether to sort the results in reversed
        order.

        ``withscores`` indicates to return the scores along with the values.
        The return type is a list of (value, score) pairs.

        ``score_cast_func`` a callable used to cast the score return value.

        ``byscore`` when set to True, returns the range of elements from the
        sorted set having scores equal or between ``start`` and ``end``.

        ``bylex`` when set to True, returns the range of elements from the
        sorted set between the ``start`` and ``end`` lexicographical closed
        range intervals.
        Valid ``start`` and ``end`` must start with ( or [, in order to specify
        whether the range interval is exclusive or inclusive, respectively.

        With ``byscore`` or ``bylex``, specify both ``offset`` and ``num``
        to return a slice of the range.

        With ``xx=True`` (Valkey 9.2+), a missing key returns ``None``.
        An existing key with no matching members still returns an empty list.

        For more information see https://valkey.io/commands/zrange
        """
        # Need to support ``desc`` also when using old redis version
        # because it was supported in 3.5.3 (of redis-py)
        if not byscore and not bylex and (offset is None and num is None) and desc:
            return self.zrevrange(  # type: ignore[misc]
                name, start, end, withscores, score_cast_func, xx=xx
            )

        return self._zrange(
            "ZRANGE",
            None,
            name,
            start,
            end,
            desc,
            byscore,
            bylex,
            withscores,
            score_cast_func,
            offset,
            num,
            xx=xx,
        )

    @overload
    def zrevrange(
        self: SyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: Literal[False] = False,
    ) -> list[StringTypeT]: ...

    @overload
    def zrevrange(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT]]: ...

    @overload
    def zrevrange(
        self: SyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: Literal[False] = False,
    ) -> ZSetScorePairsT: ...

    @overload
    def zrevrange(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: Literal[False] = False,
    ) -> Awaitable[ZSetScorePairsT]: ...

    @overload
    def zrevrange(
        self: SyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: Literal[False] = False,
    ) -> list[StringTypeT] | ZSetScorePairsT: ...

    @overload
    def zrevrange(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT] | ZSetScorePairsT]: ...

    @overload
    def zrevrange(
        self: SyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool,
    ) -> list[StringTypeT] | None: ...

    @overload
    def zrevrange(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool,
    ) -> Awaitable[list[StringTypeT] | None]: ...

    @overload
    def zrevrange(
        self: SyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool,
    ) -> ZSetScorePairsT | None: ...

    @overload
    def zrevrange(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool,
    ) -> Awaitable[ZSetScorePairsT | None]: ...

    @overload
    def zrevrange(
        self: SyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool,
    ) -> list[StringTypeT] | ZSetScorePairsT | None: ...

    @overload
    def zrevrange(
        self: AsyncClientProtocol,
        name: KeyT,
        start: int,
        end: int,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool,
    ) -> Awaitable[list[StringTypeT] | ZSetScorePairsT | None]: ...

    def zrevrange(
        self,
        name: KeyT,
        start: int,
        end: int,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool = False,
    ) -> (
        list[StringTypeT]
        | ZSetScorePairsT
        | None
        | Awaitable[list[StringTypeT] | ZSetScorePairsT | None]
    ):
        """
        Return a range of values from sorted set ``name`` between
        ``start`` and ``end`` sorted in descending order.

        ``start`` and ``end`` can be negative, indicating the end of the range.

        ``withscores`` indicates to return the scores along with the values
        The return type is a list of (value, score) pairs

        ``score_cast_func`` a callable used to cast the score return value

        With ``xx=True`` (Valkey 9.2+), a missing key returns ``None``.
        An existing key with no matching members still returns an empty list.

        For more information see https://valkey.io/commands/zrevrange
        """
        pieces: list[Any] = ["ZREVRANGE", name, start, end]
        if withscores:
            pieces.append(b"WITHSCORES")
        if xx:
            pieces.append("XX")
        options: dict[str, Any] = {
            "withscores": withscores,
            "score_cast_func": score_cast_func,
        }
        options["keys"] = name
        return self.execute_command(*pieces, **options)

    @overload
    def zrangestore(
        self: SyncClientProtocol,
        dest: KeyT,
        name: KeyT,
        start: int,
        end: int,
        byscore: bool = False,
        bylex: bool = False,
        desc: bool = False,
        offset: int | None = None,
        num: int | None = None,
    ) -> int: ...

    @overload
    def zrangestore(
        self: AsyncClientProtocol,
        dest: KeyT,
        name: KeyT,
        start: int,
        end: int,
        byscore: bool = False,
        bylex: bool = False,
        desc: bool = False,
        offset: int | None = None,
        num: int | None = None,
    ) -> Awaitable[int]: ...

    def zrangestore(
        self,
        dest: KeyT,
        name: KeyT,
        start: int,
        end: int,
        byscore: bool = False,
        bylex: bool = False,
        desc: bool = False,
        offset: int | None = None,
        num: int | None = None,
    ) -> int | Awaitable[int]:
        """
        Stores in ``dest`` the result of a range of values from sorted set
        ``name`` between ``start`` and ``end`` sorted in ascending order.

        ``start`` and ``end`` can be negative, indicating the end of the range.

        ``byscore`` when set to True, returns the range of elements from the
        sorted set having scores equal or between ``start`` and ``end``.

        ``bylex`` when set to True, returns the range of elements from the
        sorted set between the ``start`` and ``end`` lexicographical closed
        range intervals.
        Valid ``start`` and ``end`` must start with ( or [, in order to specify
        whether the range interval is exclusive or inclusive, respectively.

        ``desc`` a boolean indicating whether to sort the results in reversed
        order.

        ``offset`` and ``num`` are specified, then return a slice of the range.
        Can't be provided when using ``bylex``.

        For more information see https://valkey.io/commands/zrangestore
        """
        return self._zrange(
            "ZRANGESTORE",
            dest,
            name,
            start,
            end,
            desc,
            byscore,
            bylex,
            False,
            None,
            offset,
            num,
        )

    @overload
    def zrangebylex(
        self: SyncClientProtocol,
        name: KeyT,
        min: EncodableT,
        max: EncodableT,
        start: int | None = None,
        num: int | None = None,
        *,
        xx: Literal[False] = False,
    ) -> list[StringTypeT]: ...

    @overload
    def zrangebylex(
        self: AsyncClientProtocol,
        name: KeyT,
        min: EncodableT,
        max: EncodableT,
        start: int | None = None,
        num: int | None = None,
        *,
        xx: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT]]: ...

    @overload
    def zrangebylex(
        self: SyncClientProtocol,
        name: KeyT,
        min: EncodableT,
        max: EncodableT,
        start: int | None = None,
        num: int | None = None,
        *,
        xx: bool,
    ) -> list[StringTypeT] | None: ...

    @overload
    def zrangebylex(
        self: AsyncClientProtocol,
        name: KeyT,
        min: EncodableT,
        max: EncodableT,
        start: int | None = None,
        num: int | None = None,
        *,
        xx: bool,
    ) -> Awaitable[list[StringTypeT] | None]: ...

    def zrangebylex(
        self,
        name: KeyT,
        min: EncodableT,
        max: EncodableT,
        start: int | None = None,
        num: int | None = None,
        *,
        xx: bool = False,
    ) -> list[StringTypeT] | None | Awaitable[list[StringTypeT] | None]:
        """
        Return the lexicographical range of values from sorted set ``name``
        between ``min`` and ``max``.

        If ``start`` and ``num`` are specified, then return a slice of the
        range.

        With ``xx=True`` (Valkey 9.2+), a missing key returns ``None``.
        An existing key with no matching members still returns an empty list.

        For more information see https://valkey.io/commands/zrangebylex
        """
        if (start is not None and num is None) or (num is not None and start is None):
            raise DataError("``start`` and ``num`` must both be specified")
        pieces: list[Any] = ["ZRANGEBYLEX", name, min, max]
        if start is not None and num is not None:
            pieces.extend([b"LIMIT", start, num])
        if xx:
            pieces.append("XX")
        return self.execute_command(*pieces, keys=[name])

    @overload
    def zrevrangebylex(
        self: SyncClientProtocol,
        name: KeyT,
        max: EncodableT,
        min: EncodableT,
        start: int | None = None,
        num: int | None = None,
        *,
        xx: Literal[False] = False,
    ) -> list[StringTypeT]: ...

    @overload
    def zrevrangebylex(
        self: AsyncClientProtocol,
        name: KeyT,
        max: EncodableT,
        min: EncodableT,
        start: int | None = None,
        num: int | None = None,
        *,
        xx: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT]]: ...

    @overload
    def zrevrangebylex(
        self: SyncClientProtocol,
        name: KeyT,
        max: EncodableT,
        min: EncodableT,
        start: int | None = None,
        num: int | None = None,
        *,
        xx: bool,
    ) -> list[StringTypeT] | None: ...

    @overload
    def zrevrangebylex(
        self: AsyncClientProtocol,
        name: KeyT,
        max: EncodableT,
        min: EncodableT,
        start: int | None = None,
        num: int | None = None,
        *,
        xx: bool,
    ) -> Awaitable[list[StringTypeT] | None]: ...

    def zrevrangebylex(
        self,
        name: KeyT,
        max: EncodableT,
        min: EncodableT,
        start: int | None = None,
        num: int | None = None,
        *,
        xx: bool = False,
    ) -> list[StringTypeT] | None | Awaitable[list[StringTypeT] | None]:
        """
        Return the reversed lexicographical range of values from sorted set
        ``name`` between ``max`` and ``min``.

        If ``start`` and ``num`` are specified, then return a slice of the
        range.

        With ``xx=True`` (Valkey 9.2+), a missing key returns ``None``.
        An existing key with no matching members still returns an empty list.

        For more information see https://valkey.io/commands/zrevrangebylex
        """
        if (start is not None and num is None) or (num is not None and start is None):
            raise DataError("``start`` and ``num`` must both be specified")
        pieces: list[Any] = ["ZREVRANGEBYLEX", name, max, min]
        if start is not None and num is not None:
            pieces.extend(["LIMIT", start, num])
        if xx:
            pieces.append("XX")
        return self.execute_command(*pieces, keys=[name])

    @overload
    def zrangebyscore(
        self: SyncClientProtocol,
        name: KeyT,
        min: ZScoreBoundT,
        max: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: Literal[False] = False,
    ) -> list[StringTypeT]: ...

    @overload
    def zrangebyscore(
        self: AsyncClientProtocol,
        name: KeyT,
        min: ZScoreBoundT,
        max: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT]]: ...

    @overload
    def zrangebyscore(
        self: SyncClientProtocol,
        name: KeyT,
        min: ZScoreBoundT,
        max: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        *,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        xx: Literal[False] = False,
    ) -> ZSetScorePairsT: ...

    @overload
    def zrangebyscore(
        self: AsyncClientProtocol,
        name: KeyT,
        min: ZScoreBoundT,
        max: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        *,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        xx: Literal[False] = False,
    ) -> Awaitable[ZSetScorePairsT]: ...

    @overload
    def zrangebyscore(
        self: SyncClientProtocol,
        name: KeyT,
        min: ZScoreBoundT,
        max: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: Literal[False] = False,
    ) -> list[StringTypeT] | ZSetScorePairsT: ...

    @overload
    def zrangebyscore(
        self: AsyncClientProtocol,
        name: KeyT,
        min: ZScoreBoundT,
        max: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT] | ZSetScorePairsT]: ...

    @overload
    def zrangebyscore(
        self: SyncClientProtocol,
        name: KeyT,
        min: ZScoreBoundT,
        max: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool,
    ) -> list[StringTypeT] | None: ...

    @overload
    def zrangebyscore(
        self: AsyncClientProtocol,
        name: KeyT,
        min: ZScoreBoundT,
        max: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool,
    ) -> Awaitable[list[StringTypeT] | None]: ...

    @overload
    def zrangebyscore(
        self: SyncClientProtocol,
        name: KeyT,
        min: ZScoreBoundT,
        max: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        *,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        xx: bool,
    ) -> ZSetScorePairsT | None: ...

    @overload
    def zrangebyscore(
        self: AsyncClientProtocol,
        name: KeyT,
        min: ZScoreBoundT,
        max: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        *,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        xx: bool,
    ) -> Awaitable[ZSetScorePairsT | None]: ...

    @overload
    def zrangebyscore(
        self: SyncClientProtocol,
        name: KeyT,
        min: ZScoreBoundT,
        max: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool,
    ) -> list[StringTypeT] | ZSetScorePairsT | None: ...

    @overload
    def zrangebyscore(
        self: AsyncClientProtocol,
        name: KeyT,
        min: ZScoreBoundT,
        max: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool,
    ) -> Awaitable[list[StringTypeT] | ZSetScorePairsT | None]: ...

    def zrangebyscore(
        self,
        name: KeyT,
        min: ZScoreBoundT,
        max: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool = False,
    ) -> (
        list[StringTypeT]
        | ZSetScorePairsT
        | None
        | Awaitable[list[StringTypeT] | ZSetScorePairsT | None]
    ):
        """
        Return a range of values from the sorted set ``name`` with scores
        between ``min`` and ``max``.

        If ``start`` and ``num`` are specified, then return a slice
        of the range.

        ``withscores`` indicates to return the scores along with the values.
        The return type is a list of (value, score) pairs

        ``score_cast_func`` a callable used to cast the score return value

        With ``xx=True`` (Valkey 9.2+), a missing key returns ``None``.
        An existing key with no matching members still returns an empty list.

        For more information see https://valkey.io/commands/zrangebyscore
        """
        if (start is not None and num is None) or (num is not None and start is None):
            raise DataError("``start`` and ``num`` must both be specified")
        pieces: list[Any] = ["ZRANGEBYSCORE", name, min, max]
        if start is not None and num is not None:
            pieces.extend(["LIMIT", start, num])
        if withscores:
            pieces.append("WITHSCORES")
        if xx:
            pieces.append("XX")
        options: dict[str, Any] = {
            "withscores": withscores,
            "score_cast_func": score_cast_func,
        }
        options["keys"] = [name]
        return self.execute_command(*pieces, **options)

    @overload
    def zrevrangebyscore(
        self: SyncClientProtocol,
        name: KeyT,
        max: ZScoreBoundT,
        min: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: Literal[False] = False,
    ) -> list[StringTypeT]: ...

    @overload
    def zrevrangebyscore(
        self: AsyncClientProtocol,
        name: KeyT,
        max: ZScoreBoundT,
        min: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT]]: ...

    @overload
    def zrevrangebyscore(
        self: SyncClientProtocol,
        name: KeyT,
        max: ZScoreBoundT,
        min: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        *,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        xx: Literal[False] = False,
    ) -> ZSetScorePairsT: ...

    @overload
    def zrevrangebyscore(
        self: AsyncClientProtocol,
        name: KeyT,
        max: ZScoreBoundT,
        min: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        *,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        xx: Literal[False] = False,
    ) -> Awaitable[ZSetScorePairsT]: ...

    @overload
    def zrevrangebyscore(
        self: SyncClientProtocol,
        name: KeyT,
        max: ZScoreBoundT,
        min: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: Literal[False] = False,
    ) -> list[StringTypeT] | ZSetScorePairsT: ...

    @overload
    def zrevrangebyscore(
        self: AsyncClientProtocol,
        name: KeyT,
        max: ZScoreBoundT,
        min: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT] | ZSetScorePairsT]: ...

    @overload
    def zrevrangebyscore(
        self: SyncClientProtocol,
        name: KeyT,
        max: ZScoreBoundT,
        min: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool,
    ) -> list[StringTypeT] | None: ...

    @overload
    def zrevrangebyscore(
        self: AsyncClientProtocol,
        name: KeyT,
        max: ZScoreBoundT,
        min: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: Literal[False] = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool,
    ) -> Awaitable[list[StringTypeT] | None]: ...

    @overload
    def zrevrangebyscore(
        self: SyncClientProtocol,
        name: KeyT,
        max: ZScoreBoundT,
        min: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        *,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        xx: bool,
    ) -> ZSetScorePairsT | None: ...

    @overload
    def zrevrangebyscore(
        self: AsyncClientProtocol,
        name: KeyT,
        max: ZScoreBoundT,
        min: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        *,
        withscores: Literal[True],
        score_cast_func: Callable[[StringTypeT], Any] = float,
        xx: bool,
    ) -> Awaitable[ZSetScorePairsT | None]: ...

    @overload
    def zrevrangebyscore(
        self: SyncClientProtocol,
        name: KeyT,
        max: ZScoreBoundT,
        min: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool,
    ) -> list[StringTypeT] | ZSetScorePairsT | None: ...

    @overload
    def zrevrangebyscore(
        self: AsyncClientProtocol,
        name: KeyT,
        max: ZScoreBoundT,
        min: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool,
    ) -> Awaitable[list[StringTypeT] | ZSetScorePairsT | None]: ...

    def zrevrangebyscore(
        self,
        name: KeyT,
        max: ZScoreBoundT,
        min: ZScoreBoundT,
        start: int | None = None,
        num: int | None = None,
        withscores: bool = False,
        score_cast_func: Callable[[StringTypeT], Any] = float,
        *,
        xx: bool = False,
    ) -> (
        list[StringTypeT]
        | ZSetScorePairsT
        | None
        | Awaitable[list[StringTypeT] | ZSetScorePairsT | None]
    ):
        """
        Return a range of values from the sorted set ``name`` with scores
        between ``min`` and ``max`` in descending order.

        If ``start`` and ``num`` are specified, then return a slice
        of the range.

        ``withscores`` indicates to return the scores along with the values.
        The return type is a list of (value, score) pairs

        ``score_cast_func`` a callable used to cast the score return value

        With ``xx=True`` (Valkey 9.2+), a missing key returns ``None``.
        An existing key with no matching members still returns an empty list.

        For more information see https://valkey.io/commands/zrevrangebyscore
        """
        if (start is not None and num is None) or (num is not None and start is None):
            raise DataError("``start`` and ``num`` must both be specified")
        pieces: list[Any] = ["ZREVRANGEBYSCORE", name, max, min]
        if start is not None and num is not None:
            pieces.extend(["LIMIT", start, num])
        if withscores:
            pieces.append("WITHSCORES")
        if xx:
            pieces.append("XX")
        options: dict[str, Any] = {
            "withscores": withscores,
            "score_cast_func": score_cast_func,
        }
        options["keys"] = [name]
        return self.execute_command(*pieces, **options)

    @overload
    def zrank(
        self: SyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        withscore: Literal[False] = False,
    ) -> int | None: ...

    @overload
    def zrank(
        self: AsyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        withscore: Literal[False] = False,
    ) -> Awaitable[int | None]: ...

    @overload
    def zrank(
        self: SyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        withscore: Literal[True],
    ) -> list[int | float | StringTypeT] | None: ...

    @overload
    def zrank(
        self: AsyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        withscore: Literal[True],
    ) -> Awaitable[list[int | float | StringTypeT] | None]: ...

    @overload
    def zrank(
        self: SyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        withscore: bool = False,
    ) -> int | list[int | float | StringTypeT] | None: ...

    @overload
    def zrank(
        self: AsyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        withscore: bool = False,
    ) -> Awaitable[int | list[int | float | StringTypeT] | None]: ...

    def zrank(
        self,
        name: KeyT,
        value: EncodableT,
        withscore: bool = False,
    ) -> (
        int
        | list[int | float | StringTypeT]
        | None
        | Awaitable[int | list[int | float | StringTypeT] | None]
    ):
        """
        Returns a 0-based value indicating the rank of ``value`` in sorted set
        ``name``.
        The optional WITHSCORE argument supplements the command's
        reply with the score of the element returned.

        For more information see https://valkey.io/commands/zrank
        """
        if withscore:
            return self.execute_command("ZRANK", name, value, "WITHSCORE", keys=[name])
        return self.execute_command("ZRANK", name, value, keys=[name])

    @overload
    def zrem(self: SyncClientProtocol, name: KeyT, *values: FieldT) -> int: ...

    @overload
    def zrem(
        self: AsyncClientProtocol, name: KeyT, *values: FieldT
    ) -> Awaitable[int]: ...

    def zrem(self, name: KeyT, *values: FieldT) -> int | Awaitable[int]:
        """
        Remove member ``values`` from sorted set ``name``

        For more information see https://valkey.io/commands/zrem
        """
        return self.execute_command("ZREM", name, *values)

    @overload
    def zremrangebylex(
        self: SyncClientProtocol, name: KeyT, min: EncodableT, max: EncodableT
    ) -> int: ...

    @overload
    def zremrangebylex(
        self: AsyncClientProtocol, name: KeyT, min: EncodableT, max: EncodableT
    ) -> Awaitable[int]: ...

    def zremrangebylex(
        self, name: KeyT, min: EncodableT, max: EncodableT
    ) -> int | Awaitable[int]:
        """
        Remove all elements in the sorted set ``name`` between the
        lexicographical range specified by ``min`` and ``max``.

        Returns the number of elements removed.

        For more information see https://valkey.io/commands/zremrangebylex
        """
        return self.execute_command("ZREMRANGEBYLEX", name, min, max)

    @overload
    def zremrangebyrank(
        self: SyncClientProtocol, name: KeyT, min: int, max: int
    ) -> int: ...

    @overload
    def zremrangebyrank(
        self: AsyncClientProtocol, name: KeyT, min: int, max: int
    ) -> Awaitable[int]: ...

    def zremrangebyrank(self, name: KeyT, min: int, max: int) -> int | Awaitable[int]:
        """
        Remove all elements in the sorted set ``name`` with ranks between
        ``min`` and ``max``. Values are 0-based, ordered from smallest score
        to largest. Values can be negative indicating the highest scores.
        Returns the number of elements removed

        For more information see https://valkey.io/commands/zremrangebyrank
        """
        return self.execute_command("ZREMRANGEBYRANK", name, min, max)

    @overload
    def zremrangebyscore(
        self: SyncClientProtocol, name: KeyT, min: ZScoreBoundT, max: ZScoreBoundT
    ) -> int: ...

    @overload
    def zremrangebyscore(
        self: AsyncClientProtocol, name: KeyT, min: ZScoreBoundT, max: ZScoreBoundT
    ) -> Awaitable[int]: ...

    def zremrangebyscore(
        self, name: KeyT, min: ZScoreBoundT, max: ZScoreBoundT
    ) -> int | Awaitable[int]:
        """
        Remove all elements in the sorted set ``name`` with scores
        between ``min`` and ``max``. Returns the number of elements removed.

        For more information see https://valkey.io/commands/zremrangebyscore
        """
        return self.execute_command("ZREMRANGEBYSCORE", name, min, max)

    @overload
    def zrevrank(
        self: SyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        withscore: Literal[False] = False,
    ) -> int | None: ...

    @overload
    def zrevrank(
        self: AsyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        withscore: Literal[False] = False,
    ) -> Awaitable[int | None]: ...

    @overload
    def zrevrank(
        self: SyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        withscore: Literal[True],
    ) -> list[int | float | StringTypeT] | None: ...

    @overload
    def zrevrank(
        self: AsyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        withscore: Literal[True],
    ) -> Awaitable[list[int | float | StringTypeT] | None]: ...

    @overload
    def zrevrank(
        self: SyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        withscore: bool = False,
    ) -> int | list[int | float | StringTypeT] | None: ...

    @overload
    def zrevrank(
        self: AsyncClientProtocol,
        name: KeyT,
        value: EncodableT,
        withscore: bool = False,
    ) -> Awaitable[int | list[int | float | StringTypeT] | None]: ...

    def zrevrank(
        self,
        name: KeyT,
        value: EncodableT,
        withscore: bool = False,
    ) -> (
        int
        | list[int | float | StringTypeT]
        | None
        | Awaitable[int | list[int | float | StringTypeT] | None]
    ):
        """
        Returns a 0-based value indicating the descending rank of
        ``value`` in sorted set ``name``.
        The optional ``withscore`` argument supplements the command's
        reply with the score of the element returned.

        For more information see https://valkey.io/commands/zrevrank
        """
        if withscore:
            return self.execute_command(
                "ZREVRANK", name, value, "WITHSCORE", keys=[name]
            )
        return self.execute_command("ZREVRANK", name, value, keys=[name])

    @overload
    def zscore(
        self: SyncClientProtocol, name: KeyT, value: EncodableT
    ) -> float | None: ...

    @overload
    def zscore(
        self: AsyncClientProtocol, name: KeyT, value: EncodableT
    ) -> Awaitable[float | None]: ...

    def zscore(
        self, name: KeyT, value: EncodableT
    ) -> float | None | Awaitable[float | None]:
        """
        Return the score of element ``value`` in sorted set ``name``

        For more information see https://valkey.io/commands/zscore
        """
        return self.execute_command("ZSCORE", name, value, keys=[name])

    @overload
    def zunion(
        self: SyncClientProtocol,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        withscores: Literal[False] = False,
    ) -> list[StringTypeT]: ...

    @overload
    def zunion(
        self: AsyncClientProtocol,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        withscores: Literal[False] = False,
    ) -> Awaitable[list[StringTypeT]]: ...

    @overload
    def zunion(
        self: SyncClientProtocol,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        *,
        withscores: Literal[True],
    ) -> ZSetScorePairsT: ...

    @overload
    def zunion(
        self: AsyncClientProtocol,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        *,
        withscores: Literal[True],
    ) -> Awaitable[ZSetScorePairsT]: ...

    @overload
    def zunion(
        self: SyncClientProtocol,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        withscores: bool = False,
    ) -> list[StringTypeT] | ZSetScorePairsT: ...

    @overload
    def zunion(
        self: AsyncClientProtocol,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        withscores: bool = False,
    ) -> Awaitable[list[StringTypeT] | ZSetScorePairsT]: ...

    def zunion(
        self,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        withscores: bool = False,
    ) -> (
        list[StringTypeT]
        | ZSetScorePairsT
        | Awaitable[list[StringTypeT] | ZSetScorePairsT]
    ):
        """
        Return the union of multiple sorted sets specified by ``keys``.
        ``keys`` can be provided as dictionary of keys and their weights.
        Scores will be aggregated based on the ``aggregate``, or SUM if
        none is provided.

        For more information see https://valkey.io/commands/zunion
        """
        return self._zaggregate("ZUNION", None, keys, aggregate, withscores=withscores)

    @overload
    def zunionstore(
        self: SyncClientProtocol,
        dest: KeyT,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
    ) -> int: ...

    @overload
    def zunionstore(
        self: AsyncClientProtocol,
        dest: KeyT,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
    ) -> Awaitable[int]: ...

    def zunionstore(
        self,
        dest: KeyT,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
    ) -> int | Awaitable[int]:
        """
        Union multiple sorted sets specified by ``keys`` into
        a new sorted set, ``dest``. Scores in the destination will be
        aggregated based on the ``aggregate``, or SUM if none is provided.

        For more information see https://valkey.io/commands/zunionstore
        """
        return self._zaggregate("ZUNIONSTORE", dest, keys, aggregate)

    @overload
    def zmscore(
        self: SyncClientProtocol, key: KeyT, members: Sequence[EncodableT]
    ) -> list[float | None]: ...

    @overload
    def zmscore(
        self: AsyncClientProtocol, key: KeyT, members: Sequence[EncodableT]
    ) -> Awaitable[list[float | None]]: ...

    def zmscore(
        self, key: KeyT, members: Sequence[EncodableT]
    ) -> list[float | None] | Awaitable[list[float | None]]:
        """
        Returns the scores associated with the specified members
        in the sorted set stored at key.
        ``members`` should be a list of the member name.
        Return type is a list of score.
        If the member does not exist, a None will be returned
        in corresponding position.

        For more information see https://valkey.io/commands/zmscore
        """
        if not members:
            raise DataError("ZMSCORE members must be a non-empty list")
        pieces: list[Any] = [key] + list(members)
        return self.execute_command("ZMSCORE", *pieces, keys=[key])

    def _zaggregate(
        self,
        command: str,
        dest: KeyT | None,
        keys: Sequence[KeyT] | Mapping[AnyKeyT, float],
        aggregate: str | None = None,
        **options: Any,
    ) -> ResponseT:
        pieces: list[Any] = [command]
        if dest is not None:
            pieces.append(dest)
        pieces.append(len(keys))
        if isinstance(keys, dict):
            keys, weights = keys.keys(), keys.values()
        else:
            weights = None
        pieces.extend(keys)
        if weights:
            pieces.append(b"WEIGHTS")
            pieces.extend(weights)
        if aggregate:
            if aggregate.upper() in ["SUM", "MIN", "MAX"]:
                pieces.append(b"AGGREGATE")
                pieces.append(aggregate)
            else:
                raise DataError("aggregate can be sum, min or max.")
        if options.get("withscores", False):
            pieces.append(b"WITHSCORES")
        options["keys"] = keys
        return self.execute_command(*pieces, **options)


AsyncSortedSetCommands = SortedSetCommands


class HyperlogCommands(CommandsProtocol):
    """
    Valkey commands of HyperLogLogs data type.
    see: https://valkey.io/topics/data-types-intro#hyperloglogs
    """

    @overload
    def pfadd(self: SyncClientProtocol, name: KeyT, *values: FieldT) -> int: ...

    @overload
    def pfadd(
        self: AsyncClientProtocol, name: KeyT, *values: FieldT
    ) -> Awaitable[int]: ...

    def pfadd(self, name: KeyT, *values: FieldT) -> int | Awaitable[int]:
        """
        Adds the specified elements to the specified HyperLogLog.

        For more information see https://valkey.io/commands/pfadd
        """
        return self.execute_command("PFADD", name, *values)

    @overload
    def pfcount(self: SyncClientProtocol, *sources: KeyT) -> int: ...

    @overload
    def pfcount(self: AsyncClientProtocol, *sources: KeyT) -> Awaitable[int]: ...

    def pfcount(self, *sources: KeyT) -> int | Awaitable[int]:
        """
        Return the approximated cardinality of
        the set observed by the HyperLogLog at key(s).

        For more information see https://valkey.io/commands/pfcount
        """
        return self.execute_command("PFCOUNT", *sources)

    @overload
    def pfmerge(
        self: SyncClientProtocol, dest: KeyT, *sources: KeyT
    ) -> Literal[True]: ...

    @overload
    def pfmerge(
        self: AsyncClientProtocol, dest: KeyT, *sources: KeyT
    ) -> Awaitable[Literal[True]]: ...

    def pfmerge(
        self, dest: KeyT, *sources: KeyT
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Merge N different HyperLogLogs into a single one.

        For more information see https://valkey.io/commands/pfmerge
        """
        return self.execute_command("PFMERGE", dest, *sources)


AsyncHyperlogCommands = HyperlogCommands


class HashCommands(CommandsProtocol):
    """
    Valkey commands for Hash data type.
    see: https://valkey.io/topics/data-types-intro#valkey-hashes
    """

    @overload
    def hdel(self: SyncClientProtocol, name: KeyT, *keys: FieldT) -> int: ...

    @overload
    def hdel(
        self: AsyncClientProtocol, name: KeyT, *keys: FieldT
    ) -> Awaitable[int]: ...

    def hdel(self, name: KeyT, *keys: FieldT) -> int | Awaitable[int]:
        """
        Delete ``keys`` from hash ``name``

        For more information see https://valkey.io/commands/hdel
        """
        return self.execute_command("HDEL", name, *keys)

    @overload
    def hexists(self: SyncClientProtocol, name: KeyT, key: FieldT) -> bool: ...

    @overload
    def hexists(
        self: AsyncClientProtocol, name: KeyT, key: FieldT
    ) -> Awaitable[bool]: ...

    def hexists(self, name: KeyT, key: FieldT) -> bool | Awaitable[bool]:
        """
        Returns a boolean indicating if ``key`` exists within hash ``name``

        For more information see https://valkey.io/commands/hexists
        """
        return self.execute_command("HEXISTS", name, key, keys=[name])

    @overload
    def hget(
        self: SyncClientProtocol, name: KeyT, key: FieldT
    ) -> StringTypeT | None: ...

    @overload
    def hget(
        self: AsyncClientProtocol, name: KeyT, key: FieldT
    ) -> Awaitable[StringTypeT | None]: ...

    def hget(
        self, name: KeyT, key: FieldT
    ) -> StringTypeT | None | Awaitable[StringTypeT | None]:
        """
        Return the value of ``key`` within the hash ``name``

        For more information see https://valkey.io/commands/hget
        """
        return self.execute_command("HGET", name, key, keys=[name])

    @overload
    def hgetall(
        self: SyncClientProtocol, name: KeyT
    ) -> dict[StringTypeT, StringTypeT]: ...

    @overload
    def hgetall(
        self: AsyncClientProtocol, name: KeyT
    ) -> Awaitable[dict[StringTypeT, StringTypeT]]: ...

    def hgetall(
        self, name: KeyT
    ) -> dict[StringTypeT, StringTypeT] | Awaitable[dict[StringTypeT, StringTypeT]]:
        """
        Return a Python dict of the hash's name/value pairs

        For more information see https://valkey.io/commands/hgetall
        """
        return self.execute_command("HGETALL", name, keys=[name])

    @overload
    def hincrby(
        self: SyncClientProtocol, name: KeyT, key: FieldT, amount: int = 1
    ) -> int: ...

    @overload
    def hincrby(
        self: AsyncClientProtocol, name: KeyT, key: FieldT, amount: int = 1
    ) -> Awaitable[int]: ...

    def hincrby(self, name: KeyT, key: FieldT, amount: int = 1) -> int | Awaitable[int]:
        """
        Increment the value of ``key`` in hash ``name`` by ``amount``

        For more information see https://valkey.io/commands/hincrby
        """
        return self.execute_command("HINCRBY", name, key, amount)

    @overload
    def hincrbyfloat(
        self: SyncClientProtocol, name: KeyT, key: FieldT, amount: float = 1.0
    ) -> float: ...

    @overload
    def hincrbyfloat(
        self: AsyncClientProtocol, name: KeyT, key: FieldT, amount: float = 1.0
    ) -> Awaitable[float]: ...

    def hincrbyfloat(
        self, name: KeyT, key: FieldT, amount: float = 1.0
    ) -> float | Awaitable[float]:
        """
        Increment the value of ``key`` in hash ``name`` by floating ``amount``

        For more information see https://valkey.io/commands/hincrbyfloat
        """
        return self.execute_command("HINCRBYFLOAT", name, key, amount)

    @overload
    def hkeys(self: SyncClientProtocol, name: KeyT) -> list[StringTypeT]: ...

    @overload
    def hkeys(
        self: AsyncClientProtocol, name: KeyT
    ) -> Awaitable[list[StringTypeT]]: ...

    def hkeys(self, name: KeyT) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """
        Return the list of keys within hash ``name``

        For more information see https://valkey.io/commands/hkeys
        """
        return self.execute_command("HKEYS", name, keys=[name])

    @overload
    def hlen(self: SyncClientProtocol, name: KeyT) -> int: ...

    @overload
    def hlen(self: AsyncClientProtocol, name: KeyT) -> Awaitable[int]: ...

    def hlen(self, name: KeyT) -> int | Awaitable[int]:
        """
        Return the number of elements in hash ``name``

        For more information see https://valkey.io/commands/hlen
        """
        return self.execute_command("HLEN", name, keys=[name])

    @overload
    def hset(
        self: SyncClientProtocol,
        name: KeyT,
        key: FieldT | None = None,
        value: FieldT | None = None,
        mapping: Mapping[AnyEncodableT, EncodableT] | None = None,
        items: list[FieldT] | None = None,
    ) -> int: ...

    @overload
    def hset(
        self: AsyncClientProtocol,
        name: KeyT,
        key: FieldT | None = None,
        value: FieldT | None = None,
        mapping: Mapping[AnyEncodableT, EncodableT] | None = None,
        items: list[FieldT] | None = None,
    ) -> Awaitable[int]: ...

    def hset(
        self,
        name: KeyT,
        key: FieldT | None = None,
        value: FieldT | None = None,
        mapping: Mapping[AnyEncodableT, EncodableT] | None = None,
        items: list[FieldT] | None = None,
    ) -> int | Awaitable[int]:
        """
        Set ``key`` to ``value`` within hash ``name``,
        ``mapping`` accepts a dict of key/value pairs that will be
        added to hash ``name``.
        ``items`` accepts a list of key/value pairs that will be
        added to hash ``name``.
        Returns the number of fields that were added.

        For more information see https://valkey.io/commands/hset
        """
        if key is None and not mapping and not items:
            raise DataError("'hset' with no key value pairs")
        pieces: list[Any] = []
        if items:
            pieces.extend(items)
        if key is not None:
            pieces.extend((key, value))
        if mapping:
            for pair in mapping.items():
                pieces.extend(pair)

        return self.execute_command("HSET", name, *pieces)

    # TODO: could use a bool
    @overload
    def hsetnx(
        self: SyncClientProtocol, name: KeyT, key: FieldT, value: FieldT
    ) -> int: ...

    @overload
    def hsetnx(
        self: AsyncClientProtocol, name: KeyT, key: FieldT, value: FieldT
    ) -> Awaitable[int]: ...

    def hsetnx(self, name: KeyT, key: FieldT, value: FieldT) -> int | Awaitable[int]:
        """
        Set ``key`` to ``value`` within hash ``name`` if ``key`` does not
        exist.  Returns 1 if HSETNX created a field, otherwise 0.

        For more information see https://valkey.io/commands/hsetnx
        """
        return self.execute_command("HSETNX", name, key, value)

    # TODO: could use a bool
    @overload
    def hsetex(
        self: SyncClientProtocol,
        name: KeyT,
        key: FieldT | None = None,
        value: FieldT | None = None,
        mapping: Mapping[AnyEncodableT, EncodableT] | None = None,
        items: list[FieldT] | None = None,
        ex: ExpiryT | None = None,
        px: ExpiryT | None = None,
        exat: AbsExpiryT | None = None,
        pxat: AbsExpiryT | None = None,
        keepttl: bool = False,
        nx: bool = False,
        xx: bool = False,
        fnx: bool = False,
        fxx: bool = False,
    ) -> int: ...

    @overload
    def hsetex(
        self: AsyncClientProtocol,
        name: KeyT,
        key: FieldT | None = None,
        value: FieldT | None = None,
        mapping: Mapping[AnyEncodableT, EncodableT] | None = None,
        items: list[FieldT] | None = None,
        ex: ExpiryT | None = None,
        px: ExpiryT | None = None,
        exat: AbsExpiryT | None = None,
        pxat: AbsExpiryT | None = None,
        keepttl: bool = False,
        nx: bool = False,
        xx: bool = False,
        fnx: bool = False,
        fxx: bool = False,
    ) -> Awaitable[int]: ...

    def hsetex(
        self,
        name: KeyT,
        key: FieldT | None = None,
        value: FieldT | None = None,
        mapping: Mapping[AnyEncodableT, EncodableT] | None = None,
        items: list[FieldT] | None = None,
        ex: ExpiryT | None = None,
        px: ExpiryT | None = None,
        exat: AbsExpiryT | None = None,
        pxat: AbsExpiryT | None = None,
        keepttl: bool = False,
        nx: bool = False,
        xx: bool = False,
        fnx: bool = False,
        fxx: bool = False,
    ) -> int | Awaitable[int]:
        """
        Set key to value within hash ``name``,
        ``mapping`` accepts a dict of key/value pairs to be added to hash ``name``.
        ``items`` accepts a list of key/value pairs to be added to hash ``name``.
        Set expiration options for the hash fields.

        For more information see https://valkey.io/commands/hsetex
        """

        if key is None and not mapping and not items:
            raise DataError("'hsetex' with no key value pairs")
        if int(key is not None) + int(mapping is not None) + int(items is not None) > 1:
            raise DataError(
                "Only one of 'key/value', 'mapping', or 'items' can be specified."
            )

        if int(keepttl) + sum(arg is not None for arg in [ex, px, exat, pxat]) > 1:
            raise DataError(
                "Only one of 'ex', 'px', 'exat', 'pxat', or 'keepttl' can be specified."
            )
        if nx and xx:
            raise DataError("Only one of 'nx' or 'xx' can be specified.")
        if fnx and fxx:
            raise DataError("Only one of 'fnx' or 'fxx' can be specified.")
        pieces: list[Any] = []
        if ex is not None:
            pieces.extend(["EX", ex])
        if px is not None:
            pieces.extend(["PX", px])
        if exat is not None:
            pieces.extend(["EXAT", exat])
        if pxat is not None:
            pieces.extend(["PXAT", pxat])
        if nx:
            pieces.append("NX")
        if xx:
            pieces.append("XX")
        if fnx:
            pieces.append("FNX")
        if fxx:
            pieces.append("FXX")
        pieces.append("FIELDS")
        if key is not None and value is not None:
            pieces.append(1)  # for one field
            pieces.append(key)
            pieces.append(value)
        if mapping:
            pieces.append(len(mapping))
            for key, value in mapping.items():
                if key is None or value is None:
                    raise DataError("'hsetex' mapping contains None key or value")
                pieces.append(key)
                pieces.append(value)
        if items:
            pieces.append(len(items) // 2)
            pieces.extend(items)

        return self.execute_command("HSETEX", name, *pieces)

    @overload
    def hmset(
        self: SyncClientProtocol,
        name: KeyT,
        mapping: Mapping[AnyEncodableT, EncodableT],
    ) -> Literal[True]: ...

    @overload
    def hmset(
        self: AsyncClientProtocol,
        name: KeyT,
        mapping: Mapping[AnyEncodableT, EncodableT],
    ) -> Awaitable[Literal[True]]: ...

    def hmset(
        self, name: KeyT, mapping: Mapping[AnyEncodableT, EncodableT]
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Set key to value within hash ``name`` for each corresponding
        key and value from the ``mapping`` dict.

        For more information see https://valkey.io/commands/hmset
        """
        warnings.warn(
            f"{self.__class__.__name__}.hmset() is deprecated. "
            f"Use {self.__class__.__name__}.hset() instead.",
            DeprecationWarning,
            stacklevel=2,
        )
        if not mapping:
            raise DataError("'hmset' with 'mapping' of length 0")
        items: list[FieldT] = []
        for pair in mapping.items():
            items.extend(pair)
        return self.execute_command("HMSET", name, *items)

    @overload
    def hmget(
        self: SyncClientProtocol, name: KeyT, keys: Sequence[FieldT], *args: FieldT
    ) -> list[StringTypeT | None]: ...

    @overload
    def hmget(
        self: AsyncClientProtocol, name: KeyT, keys: Sequence[FieldT], *args: FieldT
    ) -> Awaitable[list[StringTypeT | None]]: ...

    def hmget(
        self, name: KeyT, keys: Sequence[FieldT], *args: FieldT
    ) -> list[StringTypeT | None] | Awaitable[list[StringTypeT | None]]:
        """
        Returns a list of values ordered identically to ``keys``

        For more information see https://valkey.io/commands/hmget
        """
        args = list_or_args(keys, args)
        return self.execute_command("HMGET", name, *args, keys=[name])

    @overload
    def hvals(self: SyncClientProtocol, name: KeyT) -> list[StringTypeT]: ...

    @overload
    def hvals(
        self: AsyncClientProtocol, name: KeyT
    ) -> Awaitable[list[StringTypeT]]: ...

    def hvals(self, name: KeyT) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """
        Return the list of values within hash ``name``

        For more information see https://valkey.io/commands/hvals
        """
        return self.execute_command("HVALS", name, keys=[name])

    @overload
    def hstrlen(self: SyncClientProtocol, name: KeyT, key: FieldT) -> int: ...

    @overload
    def hstrlen(
        self: AsyncClientProtocol, name: KeyT, key: FieldT
    ) -> Awaitable[int]: ...

    def hstrlen(self, name: KeyT, key: FieldT) -> int | Awaitable[int]:
        """
        Return the number of bytes stored in the value of ``key``
        within hash ``name``

        For more information see https://valkey.io/commands/hstrlen
        """
        return self.execute_command("HSTRLEN", name, key, keys=[name])


AsyncHashCommands = HashCommands


class PathHashCommands(CommandsProtocol):
    """
    Valkey commands for the Path Hash data type, added in Valkey 9.2.

    A path hash maps binary-safe paths to small hashes of fields and values,
    and supports exact lookup, prefix matching and prefix traversal.
    see: https://valkey.io/topics/path-hashes
    """

    @overload
    def phset(
        self: SyncClientProtocol,
        name: KeyT,
        path: EncodableT,
        mapping: Mapping[AnyEncodableT, EncodableT],
        fnx: bool = False,
        fxx: bool = False,
    ) -> bool: ...

    @overload
    def phset(
        self: AsyncClientProtocol,
        name: KeyT,
        path: EncodableT,
        mapping: Mapping[AnyEncodableT, EncodableT],
        fnx: bool = False,
        fxx: bool = False,
    ) -> Awaitable[bool]: ...

    def phset(
        self,
        name: KeyT,
        path: EncodableT,
        mapping: Mapping[AnyEncodableT, EncodableT],
        fnx: bool = False,
        fxx: bool = False,
    ) -> bool | Awaitable[bool]:
        """
        Set the fields and values in ``mapping`` at ``path`` in path hash ``name``.

        ``fnx`` sets the fields only if none of them exist at ``path``, and
        ``fxx`` only if all of them exist. Returns whether the fields were set.

        For more information see https://valkey.io/commands/phset
        """
        if fnx and fxx:
            raise DataError("Only one of 'fnx' or 'fxx' can be specified.")
        pieces: list[EncodableT] = [name, path]
        if fnx:
            pieces.append(b"FNX")
        if fxx:
            pieces.append(b"FXX")
        pieces.extend(_path_hash_fields("phset", mapping))
        return self.execute_command("PHSET", *pieces)

    @overload
    def phmset(
        self: SyncClientProtocol,
        name: KeyT,
        mapping: Mapping[AnyEncodableT, Mapping[AnyEncodableT, EncodableT]],
    ) -> bool: ...

    @overload
    def phmset(
        self: AsyncClientProtocol,
        name: KeyT,
        mapping: Mapping[AnyEncodableT, Mapping[AnyEncodableT, EncodableT]],
    ) -> Awaitable[bool]: ...

    def phmset(
        self,
        name: KeyT,
        mapping: Mapping[AnyEncodableT, Mapping[AnyEncodableT, EncodableT]],
    ) -> bool | Awaitable[bool]:
        """
        Set fields and values at several paths in path hash ``name``.

        ``mapping`` maps each path to a dict of the fields and values to set.

        For more information see https://valkey.io/commands/phmset
        """
        if not mapping:
            raise DataError("'phmset' with no paths")
        pieces: list[EncodableT] = [name]
        for path, fields in mapping.items():
            pieces.append(path)
            pieces.extend(_path_hash_fields("phmset", fields))
        return self.execute_command("PHMSET", *pieces)

    @overload
    def phget(
        self: SyncClientProtocol, name: KeyT, path: EncodableT, *fields: FieldT
    ) -> list[StringTypeT | None]: ...

    @overload
    def phget(
        self: AsyncClientProtocol, name: KeyT, path: EncodableT, *fields: FieldT
    ) -> Awaitable[list[StringTypeT | None]]: ...

    def phget(
        self, name: KeyT, path: EncodableT, *fields: FieldT
    ) -> list[StringTypeT | None] | Awaitable[list[StringTypeT | None]]:
        """
        Return the values of ``fields`` at ``path`` in path hash ``name``, in
        the same order, with ``None`` for each missing field.

        For more information see https://valkey.io/commands/phget
        """
        if not fields:
            raise DataError("'phget' requires at least one field")
        return self.execute_command("PHGET", name, path, *fields)

    @overload
    def phmget(
        self: SyncClientProtocol,
        name: KeyT,
        mapping: Mapping[AnyEncodableT, Iterable[FieldT]],
    ) -> list[StringTypeT | None]: ...

    @overload
    def phmget(
        self: AsyncClientProtocol,
        name: KeyT,
        mapping: Mapping[AnyEncodableT, Iterable[FieldT]],
    ) -> Awaitable[list[StringTypeT | None]]: ...

    def phmget(
        self,
        name: KeyT,
        mapping: Mapping[AnyEncodableT, Iterable[FieldT]],
    ) -> list[StringTypeT | None] | Awaitable[list[StringTypeT | None]]:
        """
        Return the values of fields at several paths in path hash ``name``.

        ``mapping`` maps each path to the fields to read there. The values are
        returned as one flat list, in path and field order, with ``None`` for
        each missing field.

        For more information see https://valkey.io/commands/phmget
        """
        if not mapping:
            raise DataError("'phmget' with no paths")
        pieces: list[EncodableT] = [name]
        for path, fields in mapping.items():
            fields = list_or_args(fields, ())
            if not fields:
                raise DataError("'phmget' requires at least one field per path")
            pieces.extend([path, b"FIELDS", len(fields), *fields])
        return self.execute_command("PHMGET", *pieces)

    @overload
    def phgetall(
        self: SyncClientProtocol, name: KeyT, path: EncodableT
    ) -> dict[StringTypeT, StringTypeT]: ...

    @overload
    def phgetall(
        self: AsyncClientProtocol, name: KeyT, path: EncodableT
    ) -> Awaitable[dict[StringTypeT, StringTypeT]]: ...

    def phgetall(
        self, name: KeyT, path: EncodableT
    ) -> dict[StringTypeT, StringTypeT] | Awaitable[dict[StringTypeT, StringTypeT]]:
        """
        Return a dict of the fields and values at ``path`` in path hash ``name``.

        For more information see https://valkey.io/commands/phgetall
        """
        return self.execute_command("PHGETALL", name, path)

    @overload
    def phdel(
        self: SyncClientProtocol, name: KeyT, path: EncodableT, *fields: FieldT
    ) -> int: ...

    @overload
    def phdel(
        self: AsyncClientProtocol, name: KeyT, path: EncodableT, *fields: FieldT
    ) -> Awaitable[int]: ...

    def phdel(
        self, name: KeyT, path: EncodableT, *fields: FieldT
    ) -> int | Awaitable[int]:
        """
        Delete ``fields`` at ``path`` in path hash ``name``, or the whole
        payload at ``path`` if no fields are given. The key is deleted when its
        last path is removed.

        For more information see https://valkey.io/commands/phdel
        """
        return self.execute_command("PHDEL", name, path, *fields)

    @overload
    def phpathdel(
        self: SyncClientProtocol,
        name: KeyT,
        path: EncodableT,
        withsubpaths: bool = False,
    ) -> int: ...

    @overload
    def phpathdel(
        self: AsyncClientProtocol,
        name: KeyT,
        path: EncodableT,
        withsubpaths: bool = False,
    ) -> Awaitable[int]: ...

    def phpathdel(
        self, name: KeyT, path: EncodableT, withsubpaths: bool = False
    ) -> int | Awaitable[int]:
        """
        Delete ``path`` from path hash ``name`` and return the number of paths
        deleted. ``withsubpaths`` also deletes every path that starts with
        ``path``. The key is deleted when its last path is removed.

        For more information see https://valkey.io/commands/phpathdel
        """
        pieces: list[EncodableT] = [name, path]
        if withsubpaths:
            pieces.append(b"WITHSUBPATHS")
        return self.execute_command("PHPATHDEL", *pieces)

    @overload
    def phpathexists(
        self: SyncClientProtocol, name: KeyT, path: EncodableT
    ) -> bool: ...

    @overload
    def phpathexists(
        self: AsyncClientProtocol, name: KeyT, path: EncodableT
    ) -> Awaitable[bool]: ...

    def phpathexists(self, name: KeyT, path: EncodableT) -> bool | Awaitable[bool]:
        """
        Return whether ``path`` exists in path hash ``name``.

        For more information see https://valkey.io/commands/phpathexists
        """
        return self.execute_command("PHPATHEXISTS", name, path)

    @overload
    def phpathcount(
        self: SyncClientProtocol, name: KeyT, prefix: EncodableT | None = None
    ) -> int: ...

    @overload
    def phpathcount(
        self: AsyncClientProtocol, name: KeyT, prefix: EncodableT | None = None
    ) -> Awaitable[int]: ...

    def phpathcount(
        self, name: KeyT, prefix: EncodableT | None = None
    ) -> int | Awaitable[int]:
        """
        Return the number of paths in path hash ``name``, or only those that
        start with ``prefix``.

        For more information see https://valkey.io/commands/phpathcount
        """
        pieces: list[EncodableT] = [name]
        if prefix is not None:
            pieces.extend([b"PREFIX", prefix])
        return self.execute_command("PHPATHCOUNT", *pieces)

    @overload
    def phprefixes(
        self: SyncClientProtocol,
        name: KeyT,
        query: EncodableT,
        lengths: bool = False,
        withvalues: bool = False,
        fields: Iterable[FieldT] | None = None,
        count: int | None = None,
        maxpathlen: int | None = None,
        excludeself: bool = False,
    ) -> list[Any]: ...

    @overload
    def phprefixes(
        self: AsyncClientProtocol,
        name: KeyT,
        query: EncodableT,
        lengths: bool = False,
        withvalues: bool = False,
        fields: Iterable[FieldT] | None = None,
        count: int | None = None,
        maxpathlen: int | None = None,
        excludeself: bool = False,
    ) -> Awaitable[list[Any]]: ...

    def phprefixes(
        self,
        name: KeyT,
        query: EncodableT,
        lengths: bool = False,
        withvalues: bool = False,
        fields: Iterable[FieldT] | None = None,
        count: int | None = None,
        maxpathlen: int | None = None,
        excludeself: bool = False,
    ) -> list[Any] | Awaitable[list[Any]]:
        """
        Return the stored paths in path hash ``name`` that are prefixes of
        ``query``, from longest to shortest.

        ``lengths`` returns the prefix lengths in bytes instead of the paths.

        ``withvalues`` returns ``(path, dict)`` tuples with each path's fields
        and values. ``fields`` returns ``(path, list)`` tuples with the values
        of those fields, with ``None`` for each missing field. Only one of
        ``withvalues`` and ``fields`` can be given.

        ``count`` limits the number of prefixes returned, ``maxpathlen`` skips
        prefixes longer than that many bytes, and ``excludeself`` leaves out
        ``query`` itself.

        For more information see https://valkey.io/commands/phprefixes
        """
        if withvalues and fields is not None:
            raise DataError("Only one of 'withvalues' or 'fields' can be specified.")
        pieces: list[EncodableT] = [name, query]
        if lengths:
            pieces.append(b"LENGTHS")
        if withvalues:
            pieces.append(b"WITHVALUES")
        if fields is not None:
            fields = list_or_args(fields, ())
            if not fields:
                raise DataError("'phprefixes' requires at least one field")
            pieces.extend([b"FIELDS", len(fields), *fields])
        if count is not None:
            pieces.extend([b"COUNT", count])
        if maxpathlen is not None:
            pieces.extend([b"MAXPATHLEN", maxpathlen])
        if excludeself:
            pieces.append(b"EXCLUDESELF")
        return self.execute_command("PHPREFIXES", *pieces, withvalues=withvalues)

    @overload
    def phscan(
        self: SyncClientProtocol,
        name: KeyT,
        path: EncodableT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
    ) -> tuple[int, dict[StringTypeT, StringTypeT]]: ...

    @overload
    def phscan(
        self: AsyncClientProtocol,
        name: KeyT,
        path: EncodableT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
    ) -> Awaitable[tuple[int, dict[StringTypeT, StringTypeT]]]: ...

    def phscan(
        self,
        name: KeyT,
        path: EncodableT,
        cursor: int = 0,
        match: PatternT | None = None,
        count: int | None = None,
    ) -> (
        tuple[int, dict[StringTypeT, StringTypeT]]
        | Awaitable[tuple[int, dict[StringTypeT, StringTypeT]]]
    ):
        """
        Incrementally return the fields and values at ``path`` in path hash
        ``name``, with the cursor to continue from (``0`` when done).

        ``match`` filters the fields by pattern, and ``count`` hints at how
        many to return per call.

        For more information see https://valkey.io/commands/phscan
        """
        pieces: list[EncodableT] = [name, path, cursor]
        if match is not None:
            pieces.extend([b"MATCH", match])
        if count is not None:
            pieces.extend([b"COUNT", count])
        return self.execute_command("PHSCAN", *pieces)

    def phscan_iter(
        self,
        name: KeyT,
        path: EncodableT,
        match: PatternT | None = None,
        count: int | None = None,
    ) -> Iterator[tuple[StringTypeT, StringTypeT]]:
        """
        Make an iterator over the fields and values at ``path`` in path hash
        ``name``, using PHSCAN, so the client doesn't need to track the cursor.

        ``match`` filters the fields by pattern, and ``count`` hints at how
        many to fetch per call.
        """
        cursor = 0
        while True:
            cursor, data = self.phscan(
                name, path, cursor=cursor, match=match, count=count
            )
            yield from data.items()
            if cursor == 0:
                break

    @overload
    def phpathscan(
        self: SyncClientProtocol,
        name: KeyT,
        cursor: EncodableT = 0,
        prefix: EncodableT | None = None,
        count: int | None = None,
    ) -> tuple[str, list[StringTypeT]]: ...

    @overload
    def phpathscan(
        self: AsyncClientProtocol,
        name: KeyT,
        cursor: EncodableT = 0,
        prefix: EncodableT | None = None,
        count: int | None = None,
    ) -> Awaitable[tuple[str, list[StringTypeT]]]: ...

    def phpathscan(
        self,
        name: KeyT,
        cursor: EncodableT = 0,
        prefix: EncodableT | None = None,
        count: int | None = None,
    ) -> tuple[str, list[StringTypeT]] | Awaitable[tuple[str, list[StringTypeT]]]:
        """
        Incrementally return the paths in path hash ``name``, in byte order,
        with the cursor to continue from (``"0"`` when done). The cursor is an
        opaque string, so pass back exactly what was returned.

        ``prefix`` only returns paths that start with it, and ``count`` hints
        at how many to return per call.

        For more information see https://valkey.io/commands/phpathscan
        """
        pieces: list[EncodableT] = [name, cursor]
        if prefix is not None:
            pieces.extend([b"PREFIX", prefix])
        if count is not None:
            pieces.extend([b"COUNT", count])
        return self.execute_command("PHPATHSCAN", *pieces)

    def phpathscan_iter(
        self,
        name: KeyT,
        prefix: EncodableT | None = None,
        count: int | None = None,
    ) -> Iterator[StringTypeT]:
        """
        Make an iterator over the paths in path hash ``name``, using
        PHPATHSCAN, so the client doesn't need to track the cursor.

        ``prefix`` only returns paths that start with it, and ``count`` hints
        at how many to fetch per call.
        """
        cursor: EncodableT = 0
        while True:
            cursor, data = self.phpathscan(
                name, cursor=cursor, prefix=prefix, count=count
            )
            yield from data
            if cursor == "0":
                break


class AsyncPathHashCommands(PathHashCommands):
    """Async versions of the Path Hash commands whose iterators need awaiting."""

    async def phscan_iter(
        self,
        name: KeyT,
        path: EncodableT,
        match: PatternT | None = None,
        count: int | None = None,
    ) -> AsyncIterator[tuple[StringTypeT, StringTypeT]]:
        """
        Make an iterator over the fields and values at ``path`` in path hash
        ``name``, using PHSCAN, so the client doesn't need to track the cursor.

        ``match`` filters the fields by pattern, and ``count`` hints at how
        many to fetch per call.
        """
        cursor = 0
        while True:
            cursor, data = await self.phscan(
                name, path, cursor=cursor, match=match, count=count
            )
            for item in data.items():
                yield item
            if cursor == 0:
                break

    async def phpathscan_iter(
        self,
        name: KeyT,
        prefix: EncodableT | None = None,
        count: int | None = None,
    ) -> AsyncIterator[StringTypeT]:
        """
        Make an iterator over the paths in path hash ``name``, using
        PHPATHSCAN, so the client doesn't need to track the cursor.

        ``prefix`` only returns paths that start with it, and ``count`` hints
        at how many to fetch per call.
        """
        cursor: EncodableT = 0
        while True:
            cursor, data = await self.phpathscan(
                name, cursor=cursor, prefix=prefix, count=count
            )
            for path in data:
                yield path
            if cursor == "0":
                break


def _path_hash_fields(
    command: str, mapping: Mapping[AnyEncodableT, EncodableT]
) -> list[EncodableT]:
    """The ``FIELDS numfields field value ...`` arguments for ``mapping``."""
    if not mapping:
        raise DataError(f"'{command}' with no field/value pairs")
    pieces: list[EncodableT] = [b"FIELDS", len(mapping)]
    for field, value in mapping.items():
        if field is None or value is None:
            raise DataError(f"'{command}' mapping contains None field or value")
        pieces.extend([field, value])
    return pieces


class Script:
    """
    An executable Lua script object returned by ``register_script``
    """

    def __init__(self, registered_client: "Valkey", script: ScriptTextT):
        self.registered_client = registered_client
        self.script = script
        # Precalculate and store the SHA1 hex digest of the script.

        if isinstance(script, str):
            # We need the encoding from the client in order to generate an
            # accurate byte representation of the script
            encoder = self.get_encoder()
            script = encoder.encode(script)
        self.sha = hashlib.sha1(script).hexdigest()

    def __call__(
        self,
        keys: Sequence[KeyT] | None = None,
        args: Iterable[EncodableT] | None = None,
        client: Union["Valkey", None] = None,
    ):
        """Execute the script, passing any required ``args``"""
        keys = keys or []
        args = args or []
        if client is None:
            client = self.registered_client
        args = tuple(keys) + tuple(args)
        # make sure the Valkey server knows about the script
        from valkey.client import Pipeline

        if isinstance(client, Pipeline):
            # Make sure the pipeline can register the script before executing.
            client.scripts.add(self)
        try:
            return client.evalsha(self.sha, len(keys), *args)
        except NoScriptError:
            # Maybe the client is pointed to a different server than the client
            # that created this instance?
            # Overwrite the sha just in case there was a discrepancy.
            self.sha = client.script_load(self.script)
            return client.evalsha(self.sha, len(keys), *args)

    def get_encoder(self):
        """Get the encoder to encode string scripts into bytes."""
        try:
            return self.registered_client.get_encoder()
        except AttributeError:
            # DEPRECATED
            # In version <=4.1.2, this was the code we used to get the encoder.
            # However, after 4.1.2 we added support for scripting in clustered
            # valkey. ClusteredValkey doesn't have a `.connection_pool` attribute
            # so we changed the Script class to use
            # `self.registered_client.get_encoder` (see above).
            # However, that is technically a breaking change, as consumers who
            # use Scripts directly might inject a `registered_client` that
            # doesn't have a `.get_encoder` field. This try/except prevents us
            # from breaking backward-compatibility. Ideally, it would be
            # removed in the next major release.
            return self.registered_client.connection_pool.get_encoder()


class AsyncScript:
    """
    An executable Lua script object returned by ``register_script``
    """

    def __init__(self, registered_client: "AsyncValkey", script: ScriptTextT):
        self.registered_client = registered_client
        self.script = script
        # Precalculate and store the SHA1 hex digest of the script.

        if isinstance(script, str):
            # We need the encoding from the client in order to generate an
            # accurate byte representation of the script
            try:
                encoder = registered_client.connection_pool.get_encoder()
            except AttributeError:
                # Cluster
                encoder = registered_client.get_encoder()
            script = encoder.encode(script)
        self.sha = hashlib.sha1(script).hexdigest()

    async def __call__(
        self,
        keys: Sequence[KeyT] | None = None,
        args: Iterable[EncodableT] | None = None,
        client: Union["AsyncValkey", None] = None,
    ):
        """Execute the script, passing any required ``args``"""
        keys = keys or []
        args = args or []
        if client is None:
            client = self.registered_client
        args = tuple(keys) + tuple(args)
        # make sure the Valkey server knows about the script
        from valkey.asyncio.client import Pipeline

        if isinstance(client, Pipeline):
            # Make sure the pipeline can register the script before executing.
            client.scripts.add(self)
        try:
            return await client.evalsha(self.sha, len(keys), *args)
        except NoScriptError:
            # Maybe the client is pointed to a different server than the client
            # that created this instance?
            # Overwrite the sha just in case there was a discrepancy.
            self.sha = await client.script_load(self.script)
            return await client.evalsha(self.sha, len(keys), *args)


class PubSubCommands(CommandsProtocol):
    """
    Valkey PubSub commands.
    see https://valkey.io/topics/pubsub
    """

    @overload
    def publish(
        self: SyncClientProtocol, channel: ChannelT, message: EncodableT, **kwargs
    ) -> int: ...

    @overload
    def publish(
        self: AsyncClientProtocol, channel: ChannelT, message: EncodableT, **kwargs
    ) -> Awaitable[int]: ...

    def publish(
        self, channel: ChannelT, message: EncodableT, **kwargs
    ) -> int | Awaitable[int]:
        """
        Publish ``message`` on ``channel``.
        Returns the number of subscribers the message was delivered to.

        For more information see https://valkey.io/commands/publish
        """
        return self.execute_command("PUBLISH", channel, message, **kwargs)

    @overload
    def spublish(
        self: SyncClientProtocol, shard_channel: ChannelT, message: EncodableT
    ) -> int: ...

    @overload
    def spublish(
        self: AsyncClientProtocol, shard_channel: ChannelT, message: EncodableT
    ) -> Awaitable[int]: ...

    def spublish(
        self, shard_channel: ChannelT, message: EncodableT
    ) -> int | Awaitable[int]:
        """
        Posts a message to the given shard channel.
        Returns the number of clients that received the message

        For more information see https://valkey.io/commands/spublish
        """
        return self.execute_command("SPUBLISH", shard_channel, message)

    @overload
    def pubsub_channels(
        self: SyncClientProtocol, pattern: PatternT = "*", **kwargs
    ) -> list[StringTypeT]: ...

    @overload
    def pubsub_channels(
        self: AsyncClientProtocol, pattern: PatternT = "*", **kwargs
    ) -> Awaitable[list[StringTypeT]]: ...

    def pubsub_channels(
        self, pattern: PatternT = "*", **kwargs
    ) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """
        Return a list of channels that have at least one subscriber

        For more information see https://valkey.io/commands/pubsub-channels
        """
        return self.execute_command("PUBSUB CHANNELS", pattern, **kwargs)

    @overload
    def pubsub_shardchannels(
        self: SyncClientProtocol, pattern: PatternT = "*", **kwargs
    ) -> list[StringTypeT]: ...

    @overload
    def pubsub_shardchannels(
        self: AsyncClientProtocol, pattern: PatternT = "*", **kwargs
    ) -> Awaitable[list[StringTypeT]]: ...

    def pubsub_shardchannels(
        self, pattern: PatternT = "*", **kwargs
    ) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        """
        Return a list of shard_channels that have at least one subscriber

        For more information see https://valkey.io/commands/pubsub-shardchannels
        """
        return self.execute_command("PUBSUB SHARDCHANNELS", pattern, **kwargs)

    @overload
    def pubsub_numpat(self: SyncClientProtocol, **kwargs) -> int: ...

    @overload
    def pubsub_numpat(self: AsyncClientProtocol, **kwargs) -> Awaitable[int]: ...

    def pubsub_numpat(self, **kwargs) -> int | Awaitable[int]:
        """
        Returns the number of subscriptions to patterns

        For more information see https://valkey.io/commands/pubsub-numpat
        """
        return self.execute_command("PUBSUB NUMPAT", **kwargs)

    @overload
    def pubsub_numsub(
        self: SyncClientProtocol, *args: ChannelT, **kwargs
    ) -> list[tuple[StringTypeT, int]]: ...

    @overload
    def pubsub_numsub(
        self: AsyncClientProtocol, *args: ChannelT, **kwargs
    ) -> Awaitable[list[tuple[StringTypeT, int]]]: ...

    def pubsub_numsub(
        self, *args: ChannelT, **kwargs
    ) -> list[tuple[StringTypeT, int]] | Awaitable[list[tuple[StringTypeT, int]]]:
        """
        Return a list of (channel, number of subscribers) tuples
        for each channel given in ``*args``

        For more information see https://valkey.io/commands/pubsub-numsub
        """
        return self.execute_command("PUBSUB NUMSUB", *args, **kwargs)

    @overload
    def pubsub_shardnumsub(
        self: SyncClientProtocol, *args: ChannelT, **kwargs
    ) -> list[tuple[StringTypeT, int]]: ...

    @overload
    def pubsub_shardnumsub(
        self: AsyncClientProtocol, *args: ChannelT, **kwargs
    ) -> Awaitable[list[tuple[StringTypeT, int]]]: ...

    def pubsub_shardnumsub(
        self, *args: ChannelT, **kwargs
    ) -> list[tuple[StringTypeT, int]] | Awaitable[list[tuple[StringTypeT, int]]]:
        """
        Return a list of (shard_channel, number of subscribers) tuples
        for each channel given in ``*args``

        For more information see https://valkey.io/commands/pubsub-shardnumsub
        """
        return self.execute_command("PUBSUB SHARDNUMSUB", *args, **kwargs)


AsyncPubSubCommands = PubSubCommands


class ScriptCommands(CommandsProtocol):
    """
    Valkey Lua script commands. see:
    https://redis.com/ebook/part-3-next-steps/chapter-11-scripting-redis-with-lua/
    """

    def _eval(
        self,
        command: str,
        script: ScriptTextT,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Any:
        return self.execute_command(command, script, numkeys, *keys_and_args)

    @overload
    def eval(
        self: SyncClientProtocol,
        script: ScriptTextT,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Any: ...

    @overload
    def eval(
        self: AsyncClientProtocol,
        script: ScriptTextT,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Awaitable[Any]: ...

    def eval(
        self, script: ScriptTextT, numkeys: int, *keys_and_args: EncodableT
    ) -> Any | Awaitable[Any]:
        """
        Execute the Lua ``script``, specifying the ``numkeys`` the script
        will touch and the key names and argument values in ``keys_and_args``.
        Returns the result of the script.

        In practice, use the object returned by ``register_script``. This
        function exists purely for Valkey API completion.

        For more information see  https://valkey.io/commands/eval
        """
        return self._eval("EVAL", script, numkeys, *keys_and_args)

    @overload
    def eval_ro(
        self: SyncClientProtocol,
        script: ScriptTextT,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Any: ...

    @overload
    def eval_ro(
        self: AsyncClientProtocol,
        script: ScriptTextT,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Awaitable[Any]: ...

    def eval_ro(
        self, script: ScriptTextT, numkeys: int, *keys_and_args: EncodableT
    ) -> Any | Awaitable[Any]:
        """
        The read-only variant of the EVAL command

        Execute the read-only Lua ``script`` specifying the ``numkeys`` the script
        will touch and the key names and argument values in ``keys_and_args``.
        Returns the result of the script.

        For more information see  https://valkey.io/commands/eval_ro
        """
        return self._eval("EVAL_RO", script, numkeys, *keys_and_args)

    def _evalsha(
        self, command: str, sha: str, numkeys: int, *keys_and_args: EncodableT
    ) -> Any:
        return self.execute_command(command, sha, numkeys, *keys_and_args)

    @overload
    def evalsha(
        self: SyncClientProtocol,
        sha: str,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Any: ...

    @overload
    def evalsha(
        self: AsyncClientProtocol,
        sha: str,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Awaitable[Any]: ...

    def evalsha(
        self, sha: str, numkeys: int, *keys_and_args: EncodableT
    ) -> Any | Awaitable[Any]:
        """
        Use the ``sha`` to execute a Lua script already registered via EVAL
        or SCRIPT LOAD. Specify the ``numkeys`` the script will touch and the
        key names and argument values in ``keys_and_args``. Returns the result
        of the script.

        In practice, use the object returned by ``register_script``. This
        function exists purely for Valkey API completion.

        For more information see  https://valkey.io/commands/evalsha
        """
        return self._evalsha("EVALSHA", sha, numkeys, *keys_and_args)

    @overload
    def evalsha_ro(
        self: SyncClientProtocol,
        sha: str,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Any: ...

    @overload
    def evalsha_ro(
        self: AsyncClientProtocol,
        sha: str,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Awaitable[Any]: ...

    def evalsha_ro(
        self, sha: str, numkeys: int, *keys_and_args: EncodableT
    ) -> Any | Awaitable[Any]:
        """
        The read-only variant of the EVALSHA command

        Use the ``sha`` to execute a read-only Lua script already registered via EVAL
        or SCRIPT LOAD. Specify the ``numkeys`` the script will touch and the
        key names and argument values in ``keys_and_args``. Returns the result
        of the script.

        For more information see  https://valkey.io/commands/evalsha_ro
        """
        return self._evalsha("EVALSHA_RO", sha, numkeys, *keys_and_args)

    @overload
    def script_exists(self: SyncClientProtocol, *args: str) -> list[bool]: ...

    @overload
    def script_exists(
        self: AsyncClientProtocol, *args: str
    ) -> Awaitable[list[bool]]: ...

    def script_exists(self, *args: str) -> list[bool] | Awaitable[list[bool]]:
        """
        Check if a script exists in the script cache by specifying the SHAs of
        each script as ``args``. Returns a list of boolean values indicating if
        if each already script exists in the cache.

        For more information see  https://valkey.io/commands/script-exists
        """
        return self.execute_command("SCRIPT EXISTS", *args)

    def script_debug(self, *args) -> NoReturn:
        raise NotImplementedError(
            "SCRIPT DEBUG is intentionally not implemented in the client."
        )

    @overload
    def script_flush(
        self: SyncClientProtocol,
        sync_type: Literal["SYNC", "ASYNC"] | None = None,
    ) -> Literal[True]: ...

    @overload
    def script_flush(
        self: AsyncClientProtocol,
        sync_type: Literal["SYNC", "ASYNC"] | None = None,
    ) -> Awaitable[Literal[True]]: ...

    def script_flush(
        self, sync_type: Literal["SYNC", "ASYNC"] | None = None
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """Flush all scripts from the script cache.

        ``sync_type`` is by default SYNC (synchronous) but it can also be
                      ASYNC.

        For more information see  https://valkey.io/commands/script-flush
        """

        # Server pre 6 had no sync_type.
        if sync_type not in ["SYNC", "ASYNC", None]:
            raise DataError(
                "SCRIPT FLUSH defaults to SYNC in server version > 6.2, or "
                "accepts SYNC/ASYNC. For older versions, "
                "of valkey leave as None."
            )
        if sync_type is None:
            pieces: list[str] = []
        else:
            pieces = [sync_type]
        return self.execute_command("SCRIPT FLUSH", *pieces)

    @overload
    def script_kill(self: SyncClientProtocol) -> Literal[True]: ...

    @overload
    def script_kill(self: AsyncClientProtocol) -> Awaitable[Literal[True]]: ...

    def script_kill(self) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Kill the currently executing Lua script

        For more information see https://valkey.io/commands/script-kill
        """
        return self.execute_command("SCRIPT KILL")

    @overload
    def script_load(self: SyncClientProtocol, script: ScriptTextT) -> str: ...

    @overload
    def script_load(
        self: AsyncClientProtocol, script: ScriptTextT
    ) -> Awaitable[str]: ...

    def script_load(self, script: ScriptTextT) -> str | Awaitable[str]:
        """
        Load a Lua ``script`` into the script cache. Returns the SHA.

        For more information see https://valkey.io/commands/script-load
        """
        return self.execute_command("SCRIPT LOAD", script)

    def register_script(self: "Valkey", script: ScriptTextT) -> Script:
        """
        Register a Lua ``script`` specifying the ``keys`` it will touch.
        Returns a Script object that is callable and hides the complexity of
        deal with scripts, keys, and shas. This is the preferred way to work
        with Lua scripts.
        """
        return Script(self, script)


class AsyncScriptCommands(ScriptCommands):
    def register_script(self: "AsyncValkey", script: ScriptTextT) -> AsyncScript:
        """
        Register a Lua ``script`` specifying the ``keys`` it will touch.
        Returns a Script object that is callable and hides the complexity of
        deal with scripts, keys, and shas. This is the preferred way to work
        with Lua scripts.
        """
        return AsyncScript(self, script)


class GeoCommands(CommandsProtocol):
    """
    Valkey Geospatial commands.
    see: https://valkey.com/valkey-best-practices/indexing-patterns/geospatial/
    """

    @overload
    def geoadd(
        self: SyncClientProtocol,
        name: KeyT,
        values: Sequence[EncodableT],
        nx: bool = False,
        xx: bool = False,
        ch: bool = False,
    ) -> int: ...

    @overload
    def geoadd(
        self: AsyncClientProtocol,
        name: KeyT,
        values: Sequence[EncodableT],
        nx: bool = False,
        xx: bool = False,
        ch: bool = False,
    ) -> Awaitable[int]: ...

    def geoadd(
        self,
        name: KeyT,
        values: Sequence[EncodableT],
        nx: bool = False,
        xx: bool = False,
        ch: bool = False,
    ) -> int | Awaitable[int]:
        """
        Add the specified geospatial items to the specified key identified
        by the ``name`` argument. The Geospatial items are given as ordered
        members of the ``values`` argument, each item or place is formed by
        the triad longitude, latitude and name.

        Note: You can use ZREM to remove elements.

        ``nx`` forces ZADD to only create new elements and not to update
        scores for elements that already exist.

        ``xx`` forces ZADD to only update scores of elements that already
        exist. New elements will not be added.

        ``ch`` modifies the return value to be the numbers of elements changed.
        Changed elements include new elements that were added and elements
        whose scores changed.

        For more information see https://valkey.io/commands/geoadd
        """
        if nx and xx:
            raise DataError("GEOADD allows either 'nx' or 'xx', not both")
        if len(values) % 3 != 0:
            raise DataError("GEOADD requires places with lon, lat and name values")
        pieces: list[Any] = [name]
        if nx:
            pieces.append("NX")
        if xx:
            pieces.append("XX")
        if ch:
            pieces.append("CH")
        pieces.extend(values)
        return self.execute_command("GEOADD", *pieces)

    @overload
    def geodist(
        self: SyncClientProtocol,
        name: KeyT,
        place1: FieldT,
        place2: FieldT,
        unit: str | None = None,
    ) -> float | None: ...

    @overload
    def geodist(
        self: AsyncClientProtocol,
        name: KeyT,
        place1: FieldT,
        place2: FieldT,
        unit: str | None = None,
    ) -> Awaitable[float | None]: ...

    def geodist(
        self, name: KeyT, place1: FieldT, place2: FieldT, unit: str | None = None
    ) -> float | None | Awaitable[float | None]:
        """
        Return the distance between ``place1`` and ``place2`` members of the
        ``name`` key.
        The units must be one of the following : m, km mi, ft. By default
        meters are used.

        For more information see https://valkey.io/commands/geodist
        """
        pieces: list[EncodableT] = [name, place1, place2]
        if unit and unit not in ("m", "km", "mi", "ft"):
            raise DataError("GEODIST invalid unit")
        elif unit:
            pieces.append(unit)
        return self.execute_command("GEODIST", *pieces, keys=[name])

    @overload
    def geohash(
        self: SyncClientProtocol, name: KeyT, *values: FieldT
    ) -> list[StringTypeT | None]: ...

    @overload
    def geohash(
        self: AsyncClientProtocol, name: KeyT, *values: FieldT
    ) -> Awaitable[list[StringTypeT | None]]: ...

    def geohash(
        self, name: KeyT, *values: FieldT
    ) -> list[StringTypeT | None] | Awaitable[list[StringTypeT | None]]:
        """
        Return the geo hash string for each item of ``values`` members of
        the specified key identified by the ``name`` argument.

        For more information see https://valkey.io/commands/geohash
        """
        return self.execute_command("GEOHASH", name, *values, keys=[name])

    @overload
    def geopos(
        self: SyncClientProtocol, name: KeyT, *values: FieldT
    ) -> list[tuple[float, float] | list[float] | None]: ...

    @overload
    def geopos(
        self: AsyncClientProtocol, name: KeyT, *values: FieldT
    ) -> Awaitable[list[tuple[float, float] | list[float] | None]]: ...

    def geopos(
        self, name: KeyT, *values: FieldT
    ) -> (
        list[tuple[float, float] | list[float] | None]
        | Awaitable[list[tuple[float, float] | list[float] | None]]
    ):
        """
        Return the positions of each item of ``values`` as members of
        the specified key identified by the ``name`` argument. Each position
        is represented by the pairs lon and lat.

        For more information see https://valkey.io/commands/geopos
        """
        return self.execute_command("GEOPOS", name, *values, keys=[name])

    @overload
    def georadius(
        self: SyncClientProtocol,
        name: KeyT,
        longitude: float,
        latitude: float,
        radius: float,
        unit: str | None = None,
        withdist: bool = False,
        withcoord: bool = False,
        withhash: bool = False,
        count: int | None = None,
        sort: str | None = None,
        *,
        store: KeyT,
        store_dist: None = None,
        any: bool = False,
    ) -> int: ...

    @overload
    def georadius(
        self: SyncClientProtocol,
        name: KeyT,
        longitude: float,
        latitude: float,
        radius: float,
        unit: str | None = None,
        withdist: bool = False,
        withcoord: bool = False,
        withhash: bool = False,
        count: int | None = None,
        sort: str | None = None,
        store: None = None,
        *,
        store_dist: KeyT,
        any: bool = False,
    ) -> int: ...

    @overload
    def georadius(
        self: SyncClientProtocol,
        name: KeyT,
        longitude: float,
        latitude: float,
        radius: float,
        unit: str | None = None,
        withdist: bool = False,
        withcoord: bool = False,
        withhash: bool = False,
        count: int | None = None,
        sort: str | None = None,
        store: None = None,
        store_dist: None = None,
        any: bool = False,
    ) -> GeoSearchReplyT: ...

    @overload
    def georadius(
        self: AsyncClientProtocol,
        name: KeyT,
        longitude: float,
        latitude: float,
        radius: float,
        unit: str | None = None,
        withdist: bool = False,
        withcoord: bool = False,
        withhash: bool = False,
        count: int | None = None,
        sort: str | None = None,
        *,
        store: KeyT,
        store_dist: None = None,
        any: bool = False,
    ) -> Awaitable[int]: ...

    @overload
    def georadius(
        self: AsyncClientProtocol,
        name: KeyT,
        longitude: float,
        latitude: float,
        radius: float,
        unit: str | None = None,
        withdist: bool = False,
        withcoord: bool = False,
        withhash: bool = False,
        count: int | None = None,
        sort: str | None = None,
        store: None = None,
        *,
        store_dist: KeyT,
        any: bool = False,
    ) -> Awaitable[int]: ...

    @overload
    def georadius(
        self: AsyncClientProtocol,
        name: KeyT,
        longitude: float,
        latitude: float,
        radius: float,
        unit: str | None = None,
        withdist: bool = False,
        withcoord: bool = False,
        withhash: bool = False,
        count: int | None = None,
        sort: str | None = None,
        store: None = None,
        store_dist: None = None,
        any: bool = False,
    ) -> Awaitable[GeoSearchReplyT]: ...

    def georadius(
        self,
        name: KeyT,
        longitude: float,
        latitude: float,
        radius: float,
        unit: str | None = None,
        withdist: bool = False,
        withcoord: bool = False,
        withhash: bool = False,
        count: int | None = None,
        sort: str | None = None,
        store: KeyT | None = None,
        store_dist: KeyT | None = None,
        any: bool = False,
    ) -> GeoSearchReplyT | int | Awaitable[GeoSearchReplyT | int]:
        """
        Return the members of the specified key identified by the
        ``name`` argument which are within the borders of the area specified
        with the ``latitude`` and ``longitude`` location and the maximum
        distance from the center specified by the ``radius`` value.

        The units must be one of the following : m, km mi, ft. By default

        ``withdist`` indicates to return the distances of each place.

        ``withcoord`` indicates to return the latitude and longitude of
        each place.

        ``withhash`` indicates to return the geohash string of each place.

        ``count`` indicates to return the number of elements up to N.

        ``sort`` indicates to return the places in a sorted way, ASC for
        nearest to fairest and DESC for fairest to nearest.

        ``store`` indicates to save the places names in a sorted set named
        with a specific key, each element of the destination sorted set is
        populated with the score got from the original geo sorted set.

        ``store_dist`` indicates to save the places names in a sorted set
        named with a specific key, instead of ``store`` the sorted set
        destination score is set with the distance.

        For more information see https://valkey.io/commands/georadius
        """
        return self._georadiusgeneric(
            "GEORADIUS",
            name,
            longitude,
            latitude,
            radius,
            unit=unit,
            withdist=withdist,
            withcoord=withcoord,
            withhash=withhash,
            count=count,
            sort=sort,
            store=store,
            store_dist=store_dist,
            any=any,
        )

    @overload
    def georadiusbymember(
        self: SyncClientProtocol,
        name: KeyT,
        member: FieldT,
        radius: float,
        unit: str | None = None,
        withdist: bool = False,
        withcoord: bool = False,
        withhash: bool = False,
        count: int | None = None,
        sort: str | None = None,
        *,
        store: KeyT,
        store_dist: None = None,
        any: bool = False,
    ) -> int: ...

    @overload
    def georadiusbymember(
        self: SyncClientProtocol,
        name: KeyT,
        member: FieldT,
        radius: float,
        unit: str | None = None,
        withdist: bool = False,
        withcoord: bool = False,
        withhash: bool = False,
        count: int | None = None,
        sort: str | None = None,
        store: None = None,
        *,
        store_dist: KeyT,
        any: bool = False,
    ) -> int: ...

    @overload
    def georadiusbymember(
        self: SyncClientProtocol,
        name: KeyT,
        member: FieldT,
        radius: float,
        unit: str | None = None,
        withdist: bool = False,
        withcoord: bool = False,
        withhash: bool = False,
        count: int | None = None,
        sort: str | None = None,
        store: None = None,
        store_dist: None = None,
        any: bool = False,
    ) -> GeoSearchReplyT: ...

    @overload
    def georadiusbymember(
        self: AsyncClientProtocol,
        name: KeyT,
        member: FieldT,
        radius: float,
        unit: str | None = None,
        withdist: bool = False,
        withcoord: bool = False,
        withhash: bool = False,
        count: int | None = None,
        sort: str | None = None,
        *,
        store: KeyT,
        store_dist: None = None,
        any: bool = False,
    ) -> Awaitable[int]: ...

    @overload
    def georadiusbymember(
        self: AsyncClientProtocol,
        name: KeyT,
        member: FieldT,
        radius: float,
        unit: str | None = None,
        withdist: bool = False,
        withcoord: bool = False,
        withhash: bool = False,
        count: int | None = None,
        sort: str | None = None,
        store: None = None,
        *,
        store_dist: KeyT,
        any: bool = False,
    ) -> Awaitable[int]: ...

    @overload
    def georadiusbymember(
        self: AsyncClientProtocol,
        name: KeyT,
        member: FieldT,
        radius: float,
        unit: str | None = None,
        withdist: bool = False,
        withcoord: bool = False,
        withhash: bool = False,
        count: int | None = None,
        sort: str | None = None,
        store: None = None,
        store_dist: None = None,
        any: bool = False,
    ) -> Awaitable[GeoSearchReplyT]: ...

    def georadiusbymember(
        self,
        name: KeyT,
        member: FieldT,
        radius: float,
        unit: str | None = None,
        withdist: bool = False,
        withcoord: bool = False,
        withhash: bool = False,
        count: int | None = None,
        sort: str | None = None,
        store: KeyT | None = None,
        store_dist: KeyT | None = None,
        any: bool = False,
    ) -> GeoSearchReplyT | int | Awaitable[GeoSearchReplyT | int]:
        """
        This command is exactly like ``georadius`` with the sole difference
        that instead of taking, as the center of the area to query, a longitude
        and latitude value, it takes the name of a member already existing
        inside the geospatial index represented by the sorted set.

        For more information see https://valkey.io/commands/georadiusbymember
        """
        return self._georadiusgeneric(
            "GEORADIUSBYMEMBER",
            name,
            member,
            radius,
            unit=unit,
            withdist=withdist,
            withcoord=withcoord,
            withhash=withhash,
            count=count,
            sort=sort,
            store=store,
            store_dist=store_dist,
            any=any,
        )

    def _georadiusgeneric(self, command: str, *args: EncodableT, **kwargs: Any) -> Any:
        pieces = list(args)
        if kwargs["unit"] and kwargs["unit"] not in ("m", "km", "mi", "ft"):
            raise DataError("GEORADIUS invalid unit")
        elif kwargs["unit"]:
            pieces.append(kwargs["unit"])
        else:
            pieces.append("m")

        if kwargs["any"] and kwargs["count"] is None:
            raise DataError("``any`` can't be provided without ``count``")

        for arg_name, byte_repr in (
            ("withdist", "WITHDIST"),
            ("withcoord", "WITHCOORD"),
            ("withhash", "WITHHASH"),
        ):
            if kwargs[arg_name]:
                pieces.append(byte_repr)

        if kwargs["count"] is not None:
            pieces.extend(["COUNT", kwargs["count"]])
            if kwargs["any"]:
                pieces.append("ANY")

        if kwargs["sort"]:
            if kwargs["sort"] == "ASC":
                pieces.append("ASC")
            elif kwargs["sort"] == "DESC":
                pieces.append("DESC")
            else:
                raise DataError("GEORADIUS invalid sort")

        if kwargs["store"] and kwargs["store_dist"]:
            raise DataError("GEORADIUS store and store_dist cant be set together")

        if kwargs["store"]:
            pieces.extend([b"STORE", kwargs["store"]])

        if kwargs["store_dist"]:
            pieces.extend([b"STOREDIST", kwargs["store_dist"]])

        return self.execute_command(command, *pieces, **kwargs)

    @overload
    def geosearch(
        self: SyncClientProtocol,
        name: KeyT,
        member: FieldT | None = None,
        longitude: float | None = None,
        latitude: float | None = None,
        unit: str = "m",
        radius: float | None = None,
        width: float | None = None,
        height: float | None = None,
        sort: str | None = None,
        count: int | None = None,
        any: bool = False,
        withcoord: bool = False,
        withdist: bool = False,
        withhash: bool = False,
    ) -> GeoSearchReplyT: ...

    @overload
    def geosearch(
        self: AsyncClientProtocol,
        name: KeyT,
        member: FieldT | None = None,
        longitude: float | None = None,
        latitude: float | None = None,
        unit: str = "m",
        radius: float | None = None,
        width: float | None = None,
        height: float | None = None,
        sort: str | None = None,
        count: int | None = None,
        any: bool = False,
        withcoord: bool = False,
        withdist: bool = False,
        withhash: bool = False,
    ) -> Awaitable[GeoSearchReplyT]: ...

    def geosearch(
        self,
        name: KeyT,
        member: FieldT | None = None,
        longitude: float | None = None,
        latitude: float | None = None,
        unit: str = "m",
        radius: float | None = None,
        width: float | None = None,
        height: float | None = None,
        sort: str | None = None,
        count: int | None = None,
        any: bool = False,
        withcoord: bool = False,
        withdist: bool = False,
        withhash: bool = False,
    ) -> GeoSearchReplyT | Awaitable[GeoSearchReplyT]:
        """
        Return the members of specified key identified by the
        ``name`` argument, which are within the borders of the
        area specified by a given shape. This command extends the
        GEORADIUS command, so in addition to searching within circular
        areas, it supports searching within rectangular areas.

        This command should be used in place of the deprecated
        GEORADIUS and GEORADIUSBYMEMBER commands.

        ``member`` Use the position of the given existing
         member in the sorted set. Can't be given with ``longitude``
         and ``latitude``.

        ``longitude`` and ``latitude`` Use the position given by
        this coordinates. Can't be given with ``member``
        ``radius`` Similar to GEORADIUS, search inside circular
        area according the given radius. Can't be given with
        ``height`` and ``width``.
        ``height`` and ``width`` Search inside an axis-aligned
        rectangle, determined by the given height and width.
        Can't be given with ``radius``

        ``unit`` must be one of the following : m, km, mi, ft.
        `m` for meters (the default value), `km` for kilometers,
        `mi` for miles and `ft` for feet.

        ``sort`` indicates to return the places in a sorted way,
        ASC for nearest to furthest and DESC for furthest to nearest.

        ``count`` limit the results to the first count matching items.

        ``any`` is set to True, the command will return as soon as
        enough matches are found. Can't be provided without ``count``

        ``withdist`` indicates to return the distances of each place.
        ``withcoord`` indicates to return the latitude and longitude of
        each place.

        ``withhash`` indicates to return the geohash string of each place.

        For more information see https://valkey.io/commands/geosearch
        """

        return self._geosearchgeneric(
            "GEOSEARCH",
            name,
            member=member,
            longitude=longitude,
            latitude=latitude,
            unit=unit,
            radius=radius,
            width=width,
            height=height,
            sort=sort,
            count=count,
            any=any,
            withcoord=withcoord,
            withdist=withdist,
            withhash=withhash,
            store=None,
            store_dist=None,
        )

    @overload
    def geosearchstore(
        self: SyncClientProtocol,
        dest: KeyT,
        name: KeyT,
        member: FieldT | None = None,
        longitude: float | None = None,
        latitude: float | None = None,
        unit: str = "m",
        radius: float | None = None,
        width: float | None = None,
        height: float | None = None,
        sort: str | None = None,
        count: int | None = None,
        any: bool = False,
        storedist: bool = False,
    ) -> int: ...

    @overload
    def geosearchstore(
        self: AsyncClientProtocol,
        dest: KeyT,
        name: KeyT,
        member: FieldT | None = None,
        longitude: float | None = None,
        latitude: float | None = None,
        unit: str = "m",
        radius: float | None = None,
        width: float | None = None,
        height: float | None = None,
        sort: str | None = None,
        count: int | None = None,
        any: bool = False,
        storedist: bool = False,
    ) -> Awaitable[int]: ...

    def geosearchstore(
        self,
        dest: KeyT,
        name: KeyT,
        member: FieldT | None = None,
        longitude: float | None = None,
        latitude: float | None = None,
        unit: str = "m",
        radius: float | None = None,
        width: float | None = None,
        height: float | None = None,
        sort: str | None = None,
        count: int | None = None,
        any: bool = False,
        storedist: bool = False,
    ) -> int | Awaitable[int]:
        """
        This command is like GEOSEARCH, but stores the result in
        ``dest``. By default, it stores the results in the destination
        sorted set with their geospatial information.
        if ``store_dist`` set to True, the command will stores the
        items in a sorted set populated with their distance from the
        center of the circle or box, as a floating-point number.

        For more information see https://valkey.io/commands/geosearchstore
        """
        return self._geosearchgeneric(
            "GEOSEARCHSTORE",
            dest,
            name,
            member=member,
            longitude=longitude,
            latitude=latitude,
            unit=unit,
            radius=radius,
            width=width,
            height=height,
            sort=sort,
            count=count,
            any=any,
            withcoord=None,
            withdist=None,
            withhash=None,
            store=None,
            store_dist=storedist,
        )

    def _geosearchgeneric(self, command: str, *args: EncodableT, **kwargs: Any) -> Any:
        pieces: list[Any] = list(args)

        # FROMMEMBER or FROMLONLAT
        if kwargs["member"] is None:
            if kwargs["longitude"] is None or kwargs["latitude"] is None:
                raise DataError("GEOSEARCH must have member or longitude and latitude")
        if kwargs["member"]:
            if kwargs["longitude"] or kwargs["latitude"]:
                raise DataError(
                    "GEOSEARCH member and longitude or latitude cant be set together"
                )
            pieces.extend([b"FROMMEMBER", kwargs["member"]])
        if kwargs["longitude"] is not None and kwargs["latitude"] is not None:
            pieces.extend([b"FROMLONLAT", kwargs["longitude"], kwargs["latitude"]])

        # BYRADIUS or BYBOX
        if kwargs["radius"] is None:
            if kwargs["width"] is None or kwargs["height"] is None:
                raise DataError("GEOSEARCH must have radius or width and height")
        if kwargs["unit"] is None:
            raise DataError("GEOSEARCH must have unit")
        if kwargs["unit"].lower() not in ("m", "km", "mi", "ft"):
            raise DataError("GEOSEARCH invalid unit")
        if kwargs["radius"]:
            if kwargs["width"] or kwargs["height"]:
                raise DataError(
                    "GEOSEARCH radius and width or height cant be set together"
                )
            pieces.extend([b"BYRADIUS", kwargs["radius"], kwargs["unit"]])
        if kwargs["width"] and kwargs["height"]:
            pieces.extend([b"BYBOX", kwargs["width"], kwargs["height"], kwargs["unit"]])

        # sort
        if kwargs["sort"]:
            if kwargs["sort"].upper() == "ASC":
                pieces.append(b"ASC")
            elif kwargs["sort"].upper() == "DESC":
                pieces.append(b"DESC")
            else:
                raise DataError("GEOSEARCH invalid sort")

        # count any
        if kwargs["count"]:
            pieces.extend([b"COUNT", kwargs["count"]])
            if kwargs["any"]:
                pieces.append(b"ANY")
        elif kwargs["any"]:
            raise DataError("GEOSEARCH ``any`` can't be provided without count")

        # other properties
        for arg_name, byte_repr in (
            ("withdist", b"WITHDIST"),
            ("withcoord", b"WITHCOORD"),
            ("withhash", b"WITHHASH"),
            ("store_dist", b"STOREDIST"),
        ):
            if kwargs[arg_name]:
                pieces.append(byte_repr)

        kwargs["keys"] = [args[0] if command == "GEOSEARCH" else args[1]]

        return self.execute_command(command, *pieces, **kwargs)


AsyncGeoCommands = GeoCommands


class ModuleCommands(CommandsProtocol):
    """
    Valkey Module commands.
    see: https://valkey.io/topics/modules-intro
    """

    @overload
    def module_load(
        self: SyncClientProtocol, path: str, *args: str
    ) -> Literal[True]: ...

    @overload
    def module_load(
        self: AsyncClientProtocol, path: str, *args: str
    ) -> Awaitable[Literal[True]]: ...

    def module_load(
        self, path: str, *args: str
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Loads the module from ``path``.
        Passes all ``*args`` to the module, during loading.
        Raises ``ModuleError`` if a module is not found at ``path``.

        For more information see https://valkey.io/commands/module-load
        """
        return self.execute_command("MODULE LOAD", path, *args)

    # TODO: module_loadex misses the parsing callback in the implementation,
    # so the return type is a string. This seems to be an oversight in the
    # implementation. It needs to be handled the same way as module_load
    @overload
    def module_loadex(
        self: SyncClientProtocol,
        path: str,
        options: list[str] | None = None,
        args: list[str] | None = None,
    ) -> StringTypeT: ...

    @overload
    def module_loadex(
        self: AsyncClientProtocol,
        path: str,
        options: list[str] | None = None,
        args: list[str] | None = None,
    ) -> Awaitable[StringTypeT]: ...

    def module_loadex(
        self,
        path: str,
        options: list[str] | None = None,
        args: list[str] | None = None,
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Loads a module from a dynamic library at runtime with configuration directives.

        For more information see https://valkey.io/commands/module-loadex
        """
        pieces: list[Any] = []
        if options is not None:
            pieces.append("CONFIG")
            pieces.extend(options)
        if args is not None:
            pieces.append("ARGS")
            pieces.extend(args)

        return self.execute_command("MODULE LOADEX", path, *pieces)

    @overload
    def module_unload(self: SyncClientProtocol, name: str) -> Literal[True]: ...

    @overload
    def module_unload(
        self: AsyncClientProtocol, name: str
    ) -> Awaitable[Literal[True]]: ...

    def module_unload(self, name: str) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Unloads the module ``name``.
        Raises ``ModuleError`` if ``name`` is not in loaded modules.

        For more information see https://valkey.io/commands/module-unload
        """
        return self.execute_command("MODULE UNLOAD", name)

    @overload
    def module_list(
        self: SyncClientProtocol,
    ) -> list[dict[StringTypeT, StringTypeT | int]]: ...

    @overload
    def module_list(
        self: AsyncClientProtocol,
    ) -> Awaitable[list[dict[StringTypeT, StringTypeT | int]]]: ...

    def module_list(
        self,
    ) -> (
        list[dict[StringTypeT, StringTypeT | int]]
        | Awaitable[list[dict[StringTypeT, StringTypeT | int]]]
    ):
        """
        Returns a list of dictionaries containing the name and version of
        all loaded modules.

        For more information see https://valkey.io/commands/module-list
        """
        return self.execute_command("MODULE LIST")

    def command_info(self) -> NoReturn:
        raise NotImplementedError(
            "COMMAND INFO is intentionally not implemented in the client."
        )

    @overload
    def command_count(self: SyncClientProtocol) -> int: ...

    @overload
    def command_count(self: AsyncClientProtocol) -> Awaitable[int]: ...

    def command_count(self) -> int | Awaitable[int]:
        return self.execute_command("COMMAND COUNT")

    @overload
    def command_getkeys(self: SyncClientProtocol, *args: str) -> list[StringTypeT]: ...

    @overload
    def command_getkeys(
        self: AsyncClientProtocol, *args: str
    ) -> Awaitable[list[StringTypeT]]: ...

    def command_getkeys(
        self, *args: str
    ) -> list[StringTypeT] | Awaitable[list[StringTypeT]]:
        return self.execute_command("COMMAND GETKEYS", *args)

    @overload
    def command(
        self: SyncClientProtocol,
    ) -> dict[str, dict[str, Any]]: ...

    @overload
    def command(
        self: AsyncClientProtocol,
    ) -> Awaitable[dict[str, dict[str, Any]]]: ...

    def command(
        self,
    ) -> dict[str, dict[str, Any]] | Awaitable[dict[str, dict[str, Any]]]:
        return self.execute_command("COMMAND")


AsyncModuleCommands = ModuleCommands


class ClusterCommands(CommandsProtocol):
    """
    Class for Valkey Cluster commands
    """

    def cluster(self, cluster_arg: str, *args, **kwargs) -> Any:
        return self.execute_command(f"CLUSTER {cluster_arg.upper()}", *args, **kwargs)

    @overload
    def readwrite(self: SyncClientProtocol, **kwargs) -> Literal[True]: ...

    @overload
    def readwrite(self: AsyncClientProtocol, **kwargs) -> Awaitable[Literal[True]]: ...

    def readwrite(self, **kwargs) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Disables read queries for a connection to a Valkey Cluster slave node.

        For more information see https://valkey.io/commands/readwrite
        """
        return self.execute_command("READWRITE", **kwargs)

    @overload
    def readonly(self: SyncClientProtocol, **kwargs) -> Literal[True]: ...

    @overload
    def readonly(self: AsyncClientProtocol, **kwargs) -> Awaitable[Literal[True]]: ...

    def readonly(self, **kwargs) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Enables read queries for a connection to a Valkey Cluster replica node.

        For more information see https://valkey.io/commands/readonly
        """
        return self.execute_command("READONLY", **kwargs)


AsyncClusterCommands = ClusterCommands


class FunctionCommands:
    """
    Valkey Function commands
    """

    @overload
    def function_load(
        self: SyncClientProtocol, code: str, replace: bool = False
    ) -> StringTypeT: ...

    @overload
    def function_load(
        self: AsyncClientProtocol, code: str, replace: bool = False
    ) -> Awaitable[StringTypeT]: ...

    def function_load(
        self, code: str, replace: bool = False
    ) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Load a library to Valkey.
        :param code: the source code (must start with
        Shebang statement that provides a metadata about the library)
        :param replace: changes the behavior to overwrite the existing library
        with the new contents.
        Return the library name that was loaded.

        For more information see https://valkey.io/commands/function-load
        """
        pieces: list[Any] = ["REPLACE"] if replace else []
        pieces.append(code)
        return self.execute_command("FUNCTION LOAD", *pieces)

    @overload
    def function_delete(self: SyncClientProtocol, library: str) -> Literal[True]: ...

    @overload
    def function_delete(
        self: AsyncClientProtocol, library: str
    ) -> Awaitable[Literal[True]]: ...

    def function_delete(self, library: str) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Delete the library called ``library`` and all its functions.

        For more information see https://valkey.io/commands/function-delete
        """
        return self.execute_command("FUNCTION DELETE", library)

    @overload
    def function_flush(
        self: SyncClientProtocol,
        mode: Literal["SYNC", "ASYNC"] = "SYNC",
    ) -> Literal[True]: ...

    @overload
    def function_flush(
        self: AsyncClientProtocol,
        mode: Literal["SYNC", "ASYNC"] = "SYNC",
    ) -> Awaitable[Literal[True]]: ...

    def function_flush(
        self,
        mode: Literal["SYNC", "ASYNC"] = "SYNC",
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Deletes all the libraries.

        For more information see https://valkey.io/commands/function-flush
        """
        return self.execute_command("FUNCTION FLUSH", mode)

    # TODO: function_list return type can be parsed into proper TypedDicts
    # (FunctionListEntryT with FunctionListFunctionT nested dicts) once
    # RESP2/RESP3 shape normalization is added to callbacks.
    @overload
    def function_list(
        self: SyncClientProtocol,
        library: str = "*",
        withcode: bool = False,
    ) -> list[FunctionListEntryT]: ...

    @overload
    def function_list(
        self: AsyncClientProtocol,
        library: str = "*",
        withcode: bool = False,
    ) -> Awaitable[list[FunctionListEntryT]]: ...

    def function_list(
        self,
        library: str = "*",
        withcode: bool = False,
    ) -> list[FunctionListEntryT] | Awaitable[list[FunctionListEntryT]]:
        """
        Return information about the functions and libraries.

        :param library: specify a pattern for matching library names
        :param withcode: cause the server to include the libraries source
            implementation in the reply
        """
        args: list[Any] = ["LIBRARYNAME", library]
        if withcode:
            args.append("WITHCODE")
        return self.execute_command("FUNCTION LIST", *args)

    def _fcall(self, command: str, function: str, numkeys: int, *keys_and_args) -> Any:
        return self.execute_command(command, function, numkeys, *keys_and_args)

    @overload
    def fcall(
        self: SyncClientProtocol,
        function: str,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Any: ...

    @overload
    def fcall(
        self: AsyncClientProtocol,
        function: str,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Awaitable[Any]: ...

    def fcall(
        self,
        function: str,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Any | Awaitable[Any]:
        """
        Invoke a function.

        For more information see https://valkey.io/commands/fcall
        """
        return self._fcall("FCALL", function, numkeys, *keys_and_args)

    @overload
    def fcall_ro(
        self: SyncClientProtocol,
        function: str,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Any: ...

    @overload
    def fcall_ro(
        self: AsyncClientProtocol,
        function: str,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Awaitable[Any]: ...

    def fcall_ro(
        self,
        function: str,
        numkeys: int,
        *keys_and_args: EncodableT,
    ) -> Any | Awaitable[Any]:
        """
        This is a read-only variant of the FCALL command that cannot
        execute commands that modify data.

        For more information see https://valkey.io/commands/fcal_ro
        """
        return self._fcall("FCALL_RO", function, numkeys, *keys_and_args)

    @overload
    def function_dump(self: SyncClientProtocol) -> bytes: ...

    @overload
    def function_dump(self: AsyncClientProtocol) -> Awaitable[bytes]: ...

    def function_dump(self) -> bytes | Awaitable[bytes]:
        """
        Return the serialized payload of loaded libraries.

        For more information see https://valkey.io/commands/function-dump
        """
        from valkey.client import NEVER_DECODE

        options = {}
        options[NEVER_DECODE] = []

        return self.execute_command("FUNCTION DUMP", **options)

    @overload
    def function_restore(
        self: SyncClientProtocol,
        payload: bytes,
        policy: Literal["FLUSH", "APPEND", "REPLACE"] = "APPEND",
    ) -> Literal[True]: ...

    @overload
    def function_restore(
        self: AsyncClientProtocol,
        payload: bytes,
        policy: Literal["FLUSH", "APPEND", "REPLACE"] = "APPEND",
    ) -> Awaitable[Literal[True]]: ...

    def function_restore(
        self,
        payload: bytes,
        policy: Literal["FLUSH", "APPEND", "REPLACE"] = "APPEND",
    ) -> Literal[True] | Awaitable[Literal[True]]:
        """
        Restore libraries from the serialized ``payload``.
        You can use the optional policy argument to provide a policy
        for handling existing libraries.

        For more information see https://valkey.io/commands/function-restore
        """
        return self.execute_command("FUNCTION RESTORE", payload, policy)

    @overload
    def function_kill(self: SyncClientProtocol) -> StringTypeT: ...

    @overload
    def function_kill(self: AsyncClientProtocol) -> Awaitable[StringTypeT]: ...

    def function_kill(self) -> StringTypeT | Awaitable[StringTypeT]:
        """
        Kill a function that is currently executing.

        For more information see https://valkey.io/commands/function-kill
        """
        return self.execute_command("FUNCTION KILL")

    # TODO: function_stats return type can be parsed into proper TypedDicts
    # (FunctionStatsRunningScriptT, FunctionStatsEnginesT) once
    # RESP2/RESP3 shape normalization is added to callbacks.
    @overload
    def function_stats(
        self: SyncClientProtocol,
    ) -> FunctionStatsT: ...

    @overload
    def function_stats(
        self: AsyncClientProtocol,
    ) -> Awaitable[FunctionStatsT]: ...

    def function_stats(
        self,
    ) -> FunctionStatsT | Awaitable[FunctionStatsT]:
        """
        Return information about the function that's currently running
        and information about the available execution engines.

        For more information see https://valkey.io/commands/function-stats
        """
        return self.execute_command("FUNCTION STATS")


AsyncFunctionCommands = FunctionCommands


class DataAccessCommands(
    BasicKeyCommands,
    HyperlogCommands,
    HashCommands,
    PathHashCommands,
    GeoCommands,
    ListCommands,
    ScanCommands,
    SetCommands,
    StreamCommands,
    SortedSetCommands,
):
    """
    A class containing all of the implemented data access valkey commands.
    This class is to be used as a mixin for synchronous Valkey clients.
    """


class AsyncDataAccessCommands(
    AsyncBasicKeyCommands,
    AsyncHyperlogCommands,
    AsyncHashCommands,
    AsyncPathHashCommands,
    AsyncGeoCommands,
    AsyncListCommands,
    AsyncScanCommands,
    AsyncSetCommands,
    AsyncStreamCommands,
    AsyncSortedSetCommands,
):
    """
    A class containing all of the implemented data access valkey commands.
    This class is to be used as a mixin for asynchronous Valkey clients.
    """


class CoreCommands(
    ACLCommands,
    ClusterCommands,
    DataAccessCommands,
    ManagementCommands,
    ModuleCommands,
    PubSubCommands,
    ScriptCommands,
    FunctionCommands,
):
    """
    A class containing all of the implemented valkey commands. This class is
    to be used as a mixin for synchronous Valkey clients.
    """


class AsyncCoreCommands(
    AsyncACLCommands,
    AsyncClusterCommands,
    AsyncDataAccessCommands,
    AsyncManagementCommands,
    AsyncModuleCommands,
    AsyncPubSubCommands,
    AsyncScriptCommands,
    AsyncFunctionCommands,
):
    """
    A class containing all of the implemented valkey commands. This class is
    to be used as a mixin for asynchronous Valkey clients.
    """
