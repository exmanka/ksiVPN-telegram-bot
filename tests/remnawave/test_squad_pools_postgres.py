"""Opt in with SQUAD_TEST_DSN pointing to a disposable PostgreSQL database."""
import os
from contextlib import nullcontext
from pathlib import Path
from uuid import uuid4

import asyncpg
import pytest

from scripts import provision_remnawave_client as provision
from scripts import sync_remnawave_squads as sync
from src.database import remnawave_db


MIGRATIONS = Path(__file__).resolve().parents[2] / 'postgres' / 'migrations'


@pytest.fixture
async def db(monkeypatch):
    dsn = os.getenv('SQUAD_TEST_DSN')
    if not dsn:
        pytest.skip('Set SQUAD_TEST_DSN to run PostgreSQL pool tests')
    conn = await asyncpg.connect(dsn)
    try:
        # All tables and sequences are local to this connection.
        await conn.execute('SET search_path TO pg_temp')
        for migration in ('006_remnawave_internal_squads.sql', '007_remnawave_squads_is_assignable.sql'):
            await conn.execute((MIGRATIONS / migration).read_text())
        await sync._upsert_squad(conn, uuid4(), 'existing')
        await conn.execute((MIGRATIONS / '016_remnawave_squad_pools.sql').read_text())
        monkeypatch.setattr(remnawave_db, 'acquire', lambda: nullcontext(conn))
        yield conn
    finally:
        await conn.close()


async def assert_selection(db, *allowed):
    for selected in (await remnawave_db.get_random_remnawave_pool_squads(),
                     await provision._get_random_pool_squads(db)):
        assert len(selected) == len(set(selected))
        assert set(selected) in allowed


async def test_whole_pools_and_overlapping_membership(db):
    basic, bypass, shared, single = uuid4(), uuid4(), uuid4(), uuid4()
    await assert_selection(db, set())
    await db.executemany(
        'INSERT INTO remnawave_internal_squads (squad_uuid, name, pool_ids) VALUES ($1, $2, $3)',
        [(basic, 'basic', [1, 1, None]), (bypass, 'bypass', [2]),
         (shared, 'shared', [1, 2]), (single, 'single', [3])],
    )
    await assert_selection(db, {basic, shared}, {bypass, shared}, {single})
    await db.execute("UPDATE remnawave_internal_squads SET is_assignable = FALSE WHERE squad_uuid = $1", shared)
    await assert_selection(db, {single})
    await db.execute("UPDATE remnawave_internal_squads SET is_active = FALSE WHERE squad_uuid = $1", single)
    await assert_selection(db, set())
    await db.execute("UPDATE remnawave_internal_squads SET is_assignable = TRUE WHERE squad_uuid = $1", shared)
    await db.execute("UPDATE remnawave_internal_squads SET is_active = FALSE WHERE squad_uuid = $1", bypass)
    await assert_selection(db, {basic, shared})


async def test_sync_preserves_membership_and_disables_whole_pool(db):
    basic, bypass, new = uuid4(), uuid4(), uuid4()
    for squad, name in [(basic, 'basic'), (bypass, 'bypass')]:
        await sync._upsert_squad(db, squad, name)
    await db.execute("UPDATE remnawave_internal_squads SET pool_ids = '{1}' WHERE squad_uuid = ANY($1::uuid[])",
                     [basic, bypass])
    await sync._upsert_squad(db, new, 'new')
    assert await db.fetchval('SELECT pool_ids FROM remnawave_internal_squads WHERE squad_uuid = $1', new) == []
    await assert_selection(db, {basic, bypass})
    await sync._deactivate_missing(db, [basic, new])
    await assert_selection(db, set())
    await sync._upsert_squad(db, bypass, 'renamed')
    await assert_selection(db, {basic, bypass})
