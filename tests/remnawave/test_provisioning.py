from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import httpx
import pytest

from scripts import provision_remnawave_client as provision
from src.services import remnawave_service as service


EXPIRES = datetime(2030, 1, 1, tzinfo=timezone.utc)
POOL = [uuid4(), uuid4()]
USER = SimpleNamespace(uuid=uuid4(), username='tg_123', expire_at=EXPIRES, subscription_url='https://example.com/sub')


async def test_registration_reuses_complete_pool_on_retry(monkeypatch):
    select = AsyncMock(return_value=POOL)
    create = AsyncMock(side_effect=[httpx.ConnectError('offline'), USER])
    monkeypatch.setattr(service.remnawave_db, 'get_random_remnawave_pool_squads', select)
    monkeypatch.setattr(service.remnawave_sdk.users, 'create_user', create)
    monkeypatch.setattr(service, '_RETRY_DELAYS', (0,))

    result = await service.create_panel_user(123, None, EXPIRES)

    assert result == (USER.uuid, USER.subscription_url)
    select.assert_awaited_once_with()
    assert [call.args[0].active_internal_squads for call in create.await_args_list] == [POOL, POOL]


async def test_registration_without_pool_still_creates_user(monkeypatch, caplog):
    create = AsyncMock(return_value=USER)
    monkeypatch.setattr(service.remnawave_db, 'get_random_remnawave_pool_squads', AsyncMock(return_value=[]))
    monkeypatch.setattr(service.remnawave_sdk.users, 'create_user', create)

    await service.create_panel_user(123, None, EXPIRES)

    create.assert_awaited_once()
    assert create.await_args.args[0].active_internal_squads is None
    assert 'No eligible Remnawave pools' in caplog.text


@pytest.fixture
def manual(monkeypatch):
    for key in ('POSTGRES_DB', 'POSTGRES_USER', 'POSTGRES_PASSWORD'):
        monkeypatch.setattr(provision, key, 'test')
    client = dict(telegram_id=123, username=None, expiration_date=EXPIRES, remnawave_uuid=None)
    conn = AsyncMock()
    users = AsyncMock()
    users.get_users_by_telegram_id.return_value = []
    users.create_user.return_value = USER
    select = AsyncMock(return_value=POOL)
    monkeypatch.setattr(provision, 'asyncpg', SimpleNamespace(connect=AsyncMock(return_value=conn)))
    monkeypatch.setattr(provision, '_build_sdk', lambda: SimpleNamespace(users=users))
    monkeypatch.setattr(provision, '_get_client', AsyncMock(return_value=client))
    monkeypatch.setattr(provision, '_get_random_pool_squads', select)
    return conn, users, select


@pytest.mark.parametrize('squads', [POOL, []])
async def test_manual_creation(manual, squads, caplog):
    conn, users, select = manual
    select.return_value = squads

    await provision.main(client_id=1, apply=True)

    select.assert_awaited_once_with(conn)
    users.create_user.assert_awaited_once()
    assert users.create_user.await_args.args[0].active_internal_squads == (squads or None)
    assert ('No eligible Remnawave pools' in caplog.text) == (not squads)
    conn.execute.assert_awaited_once()


async def test_manual_dry_run_only_previews_pool(manual, caplog):
    conn, users, select = manual
    caplog.set_level('INFO', logger=provision.logger.name)

    await provision.main(client_id=1, apply=False)

    select.assert_awaited_once_with(conn)
    assert all(str(squad) in caplog.text for squad in POOL)
    users.create_user.assert_not_awaited()
    users.update_user.assert_not_awaited()
    conn.execute.assert_not_awaited()


async def test_manual_link_preserves_existing_squads(manual):
    conn, users, select = manual
    users.get_users_by_telegram_id.return_value = [USER]

    await provision.main(client_id=1, apply=True)

    select.assert_not_awaited()
    users.create_user.assert_not_awaited()
    users.update_user.assert_awaited_once()
    assert users.update_user.await_args.args[0].model_fields_set == {'uuid', 'expire_at'}
    conn.execute.assert_awaited_once()
