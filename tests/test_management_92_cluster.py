import pytest

from tests.conftest import skip_if_server_version_lt

pytestmark = [pytest.mark.onlycluster, skip_if_server_version_lt("9.2.0")]


def test_management_cluster_routing(r):
    name = "valkey-py-cluster-test-role"
    all_nodes = {node.name for node in r.get_nodes()}
    primaries = {node.name for node in r.get_primaries()}
    try:
        created = r.acl_setrole(name, "+get", "~data:*")
        assert set(created) == all_nodes
        assert all(value is True for value in created.values())
        roles = r.acl_roles()
        assert set(roles) == all_nodes
        assert all(name in names for names in roles.values())
        details = r.acl_getrole(name)
        assert set(details) == all_nodes
        assert all(role["keys"] == b"~data:*" for role in details.values())
        digests = r.acl_digest()
        assert set(digests) == all_nodes
        assert all(
            isinstance(value, str) and len(value) == 64 for value in digests.values()
        )
        reset = r.hotkeys_reset()
        assert set(reset) == primaries
        assert all(value is True for value in reset.values())
        assert set(r.hotkeys_get()) == primaries
        assert r.config_info("maxmemory")[0]["name"] == b"maxmemory"
    finally:
        deleted = r.acl_delrole(name)
        assert set(deleted) == all_nodes
