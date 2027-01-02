import datetime

import pytest

from valkey.exceptions import DataError, ResponseError

from .conftest import skip_if_server_version_lt

pytestmark = skip_if_server_version_lt("9.2.0")


def test_increx_integer_and_float(r):
    assert r.increx("counter") == (1, 1)
    assert r.increx("counter", 4) == (5, 4)
    assert r.increx("counter", -2) == (3, -2)
    assert r.increx("fraction", 0.25) == (0.25, 0.25)
    result = r.increx("fraction", 0.5)
    assert result == (0.75, 0.5)
    assert all(isinstance(value, float) for value in result)
    assert all(isinstance(value, int) for value in r.increx("counter"))


def test_increx_conditions(r):
    assert r.increx("counter", xx=True) == (0, 0)
    assert not r.exists("counter")
    assert r.increx("counter", 5, nx=True) == (5, 5)
    assert r.increx("counter", 8, nx=True) == (5, 0)
    assert r.increx("counter", 2, xx=True) == (7, 2)


@pytest.mark.parametrize("amount", [5, 5.0])
def test_increx_bounds(r, amount):
    assert r.increx("counter", amount, ubound=3) == (0, 0)
    assert not r.exists("counter")
    assert r.increx("counter", amount, ubound=3, saturate=True) == (3, 3)
    assert r.increx("counter", -amount, lbound=0, saturate=True) == (0, -3)


@pytest.mark.parametrize("expiry", ["ex", "px", "exat", "pxat"])
def test_increx_expiry(r, expiry):
    now = datetime.datetime.now(datetime.timezone.utc)
    value = {
        "ex": datetime.timedelta(seconds=120),
        "px": datetime.timedelta(seconds=120),
        "exat": now + datetime.timedelta(seconds=120),
        "pxat": now + datetime.timedelta(seconds=120),
    }[expiry]
    assert r.increx("counter", 2, **{expiry: value}) == (2, 2)
    assert 0 < r.pttl("counter") <= 120000
    assert r.increx("counter", persist=True) == (3, 1)
    assert r.pttl("counter") == -1


def test_increx_enx_preserves_existing_expiry(r):
    r.set("counter", 5, px=120000)
    assert r.increx("counter", px=600000, enx=True) == (6, 1)
    assert 0 < r.pttl("counter") <= 120000
    r.persist("counter")
    assert r.increx("counter", px=600000, enx=True) == (7, 1)
    assert 120000 < r.pttl("counter") <= 600000


@pytest.mark.parametrize(
    "options",
    [
        {"nx": True, "xx": True},
        {"ex": 1, "px": 1},
        {"exat": 1, "pxat": 1},
        {"persist": True, "ex": 1},
        {"enx": True},
        {"enx": True, "persist": True},
    ],
)
def test_increx_rejects_conflicting_options(r, options):
    with pytest.raises(DataError):
        r.increx("counter", **options)
    assert not r.exists("counter")


def test_increx_wrong_type_and_pipeline(r):
    r.rpush("list", "item")
    with pytest.raises(ResponseError, match="WRONGTYPE"):
        r.increx("list")
    with r.pipeline() as pipe:
        pipe.increx("{increx}:counter", 2)
        pipe.increx("{increx}:fraction", 0.5)
        assert pipe.execute() == [(2, 2), (0.5, 0.5)]


def test_increx_preserves_large_integer_precision(r):
    r.set("counter", 9007199254740992)
    assert r.increx("counter") == (9007199254740993, 1)


@pytest.mark.parametrize("amount", [True, "1", None])
def test_increx_rejects_invalid_amount(r, amount):
    with pytest.raises(DataError, match="amount"):
        r.increx("counter", amount)
    assert not r.exists("counter")
