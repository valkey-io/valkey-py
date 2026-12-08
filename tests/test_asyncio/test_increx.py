import datetime

import pytest

from tests.conftest import skip_if_server_version_lt
from valkey.exceptions import DataError, ResponseError

pytestmark = skip_if_server_version_lt("9.2.0")


async def test_increx_integer_and_float(r):
    assert await r.increx("counter") == (1, 1)
    assert await r.increx("counter", 4) == (5, 4)
    assert await r.increx("counter", -2) == (3, -2)
    assert await r.increx("fraction", 0.25) == (0.25, 0.25)
    result = await r.increx("fraction", 0.5)
    assert result == (0.75, 0.5)
    assert all(isinstance(value, float) for value in result)
    assert all(isinstance(value, int) for value in (await r.increx("counter")))


async def test_increx_conditions(r):
    assert await r.increx("counter", xx=True) == (0, 0)
    assert not await r.exists("counter")
    assert await r.increx("counter", 5, nx=True) == (5, 5)
    assert await r.increx("counter", 8, nx=True) == (5, 0)
    assert await r.increx("counter", 2, xx=True) == (7, 2)


@pytest.mark.parametrize("amount", [5, 5.0])
async def test_increx_bounds(r, amount):
    assert await r.increx("counter", amount, ubound=3) == (0, 0)
    assert not await r.exists("counter")
    assert await r.increx("counter", amount, ubound=3, saturate=True) == (3, 3)
    assert await r.increx("counter", -amount, lbound=0, saturate=True) == (0, -3)


@pytest.mark.parametrize("expiry", ["ex", "px", "exat", "pxat"])
async def test_increx_expiry(r, expiry):
    now = datetime.datetime.now(datetime.timezone.utc)
    value = {
        "ex": datetime.timedelta(seconds=120),
        "px": datetime.timedelta(seconds=120),
        "exat": now + datetime.timedelta(seconds=120),
        "pxat": now + datetime.timedelta(seconds=120),
    }[expiry]
    assert await r.increx("counter", 2, **{expiry: value}) == (2, 2)
    assert 0 < await r.pttl("counter") <= 120000
    assert await r.increx("counter", persist=True) == (3, 1)
    assert await r.pttl("counter") == -1


async def test_increx_enx_preserves_existing_expiry(r):
    await r.set("counter", 5, px=120000)
    assert await r.increx("counter", px=600000, enx=True) == (6, 1)
    assert 0 < await r.pttl("counter") <= 120000
    await r.persist("counter")
    assert await r.increx("counter", px=600000, enx=True) == (7, 1)
    assert 120000 < await r.pttl("counter") <= 600000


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
async def test_increx_rejects_conflicting_options(r, options):
    with pytest.raises(DataError):
        await r.increx("counter", **options)
    assert not await r.exists("counter")


async def test_increx_wrong_type_and_pipeline(r):
    await r.rpush("list", "item")
    with pytest.raises(ResponseError, match="WRONGTYPE"):
        await r.increx("list")
    async with r.pipeline() as pipe:
        pipe.increx("{increx}:counter", 2)
        pipe.increx("{increx}:fraction", 0.5)
        assert await pipe.execute() == [(2, 2), (0.5, 0.5)]


async def test_increx_preserves_large_integer_precision(r):
    await r.set("{increx}:counter", 9007199254740992)
    assert await r.increx("{increx}:counter") == (9007199254740993, 1)


@pytest.mark.parametrize("amount", [True, "1", None])
async def test_increx_rejects_invalid_amount(r, amount):
    with pytest.raises(DataError, match="amount"):
        await r.increx("{increx}:counter", amount)
    assert not await r.exists("{increx}:counter")
