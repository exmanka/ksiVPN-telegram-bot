<div align="center">
   <img src="https://github.com/exmanka/ksiVPN-telegram-bot/assets/74555362/38b4bf5b-bfa8-4904-b8e8-4c492c4eb872"/>
</div>

<div align="center">

[![docker-info](https://img.shields.io/badge/Deploy_with-Docker-royalblue?style=flat-square)](https://docs.docker.com/compose/release-notes/)
[![python-version](https://img.shields.io/badge/python-3.12-royalblue?style=flat-square)](https://github.com/exmanka/ksiVPN-telegram-bot/releases)
[![aiogram-version](https://img.shields.io/badge/aiogram-3.27.0-royalblue?style=flat-square)](https://pypi.org/project/aiogram/)
[![remnawave-version](https://img.shields.io/badge/remnawave-2.8.1-royalblue?style=flat-square)](https://pypi.org/project/remnawave-api/)
[![asyncpg-version](https://img.shields.io/badge/asyncpg-0.31.0-blue?style=flat-square)](https://pypi.org/project/asyncpg/)
[![apscheduler-version](https://img.shields.io/badge/apscheduler-3.11.2-blue?style=flat-square)](https://pypi.org/project/APScheduler/)
[![gpt4free-version](https://img.shields.io/badge/g4f-0.3.0-blue?style=flat-square)](https://pypi.org/project/g4f/)
[![yookassa-version](https://img.shields.io/badge/yookassa-3.10.1-blue?style=flat-square)](https://pypi.org/project/yookassa/)
[![nalogo-version](https://img.shields.io/badge/nalogo-1.0.0-blue?style=flat-square)](https://pypi.org/project/nalogo/)
[![telegram-channel](https://img.shields.io/endpoint?label=Channel&style=flat-square&url=https%3A%2F%2Ftg.sumanjay.workers.dev%2F%2Bxkh2-7JJQ183YzJi&color=%2326A5E4)](https://t.me/+VocvIz4dZaAyNjE6)
[![telegram-bot](https://img.shields.io/badge/Enjoy-ksiVPN_bot-limegreen?style=flat-square&logo=telegram)](https://t.me/ksiVPN_bot)

</div>

# ksiVPN Telegram Bot
<div align="center">

![showcase-en](https://github.com/exmanka/ksiVPN-telegram-bot/assets/74555362/dada862c-4ac0-497a-a12c-9da410d064d6)
![showcase-ru](https://github.com/exmanka/ksiVPN-telegram-bot/assets/74555362/8db6ac46-61af-41fa-99bf-5bc32b0bc1e8)

</div>

Multifunctional telegram bot for ksiVPN project built on the Aiogram 3 framework. Handles subscriber onboarding, multi-provider payments (YooMoney + YooKassa) with optional ФНС fiscalization via «Мой налог», automated subscription lifecycle and expiry notifications, and VPN access provisioning through Remnawave Panel. Deploys with Docker Compose — PostgreSQL 17, Redis 8, and an optional built-in Caddy TLS reverse proxy included.

## Features
1. **Aiogram 3.27 support with Redis-backed FSM storage**
1. **PostgreSQL usage**
1. **Remnawave Panel integration for VPN access provisioning**
1. **Multi-provider payments: YooMoney P2P + YooKassa acquiring**
1. **Payment fiscalization via «Мой налог» (nalogo SDK, direct ФНС integration)**
1. **Subscription mechanics: 30-day renewal, expiry notifications (1d / 3d / 7d before)**
1. **Promocode mechanics: referral, global and local promo codes**
1. **Referral system mechanics**
1. **Personal account with subscription URL and device limit**
1. **YAML-based localization (ru / en)**
1. **Dynaconf + Pydantic typed configuration**
1. ChatGPT fallback for unrecognized messages (g4f + PollinationsAI, no API key required)
1. Rapid deployment via Docker Compose (PostgreSQL 17 + Redis 8 + optional Caddy TLS)
1. Database backups via bot (daily × 7, weekly × 4, monthly × 12)
1. SOCKS5 proxy support for Telegram API
1. Fully asynchronous codebase
1. Structured logging with rotation

## Use Case diagram
Use Case diagram can be found [here](https://github.com/exmanka/ksiVPN-telegram-bot/assets/74555362/36163ea2-810c-4a70-b97a-cb54df6b8a60).

## PostgreSQL database diagram
[![db-diagram](https://github.com/user-attachments/assets/28eb7645-5f7a-4229-a0d2-331e39c28250)](https://drawsql.app/teams/trycatch-1/diagrams/ksivpn-tgbot-postgres)

## Installation

### Prerequisites
1. [Docker Engine](https://docs.docker.com/engine/install/) with the Compose plugin is installed
2. [Git](https://git-scm.com/book/en/v2/Getting-Started-Installing-Git) is installed
3. A running [Remnawave Panel](https://github.com/remnawave/panel) instance (≥ 2.8.0) with API token
4. Telegram bot token from [BotFather](https://t.me/BotFather) and your Telegram user ID
5. At least one payment provider account — [YooMoney](https://yoomoney.ru) or [YooKassa](https://yookassa.ru)

### 1. Clone the repository
```bash
git clone https://github.com/exmanka/ksiVPN-telegram-bot.git
cd ksiVPN-telegram-bot
```

### 2. Configure environment
The bot is configured via two `.env` files: `.env` holds shared defaults (committed to the repository), `.env.local` holds your secrets and overrides (not committed). Both files are passed on every `docker compose` invocation — later `--env-file` wins on key collision, so `.env.local` overrides `.env`.

Create `.env.local` with **at minimum** these mandatory values:

```env
# Bot — token from BotFather, your numeric Telegram user ID
DOTENV_TGBOT_BOT_TOKEN=<your-bot-token>
DOTENV_TGBOT_ADMIN_ID=<your-telegram-user-id>

# Remnawave Panel — base URL and API token
DOTENV_TGBOT_REMNAWAVE_BASE_URL=https://panel.example.com
DOTENV_TGBOT_REMNAWAVE_TOKEN=<panel-api-token>

# Database — passwords for PostgreSQL and Redis
DOTENV_POSTGRES_PASSWORD=<strong-password>
DOTENV_REDIS_PASSWORD=<strong-password>

# At least one payment provider must be fully configured (see step 3).
# Both YooMoney and YooKassa are enabled by default, so each requires its
# credentials — or disable the one you don't use.
DOTENV_TGBOT_PAYMENTS_YOOMONEY_TOKEN=<wallet-oauth-token>
DOTENV_TGBOT_PAYMENTS_YOOMONEY_NOTIFICATION_SECRET=<hmac-sha256-secret>
DOTENV_TGBOT_PAYMENTS_YOOKASSA_SHOP_ID=<shop-id>
DOTENV_TGBOT_PAYMENTS_YOOKASSA_SECRET_KEY=<secret-key>
```

> The `.env` file ships sensible defaults for everything else (image tags, ports, PostgreSQL/Redis usernames, timezone, etc.). You only need to touch `.env` if you want to change those defaults. A full reference of every available variable is in the [Environment variables](#environment-variables) chapter below.

### 3. Configure payment providers

**YooMoney** (enabled by default):
```env
DOTENV_TGBOT_PAYMENTS_YOOMONEY_TOKEN=<wallet-oauth-token>
DOTENV_TGBOT_PAYMENTS_YOOMONEY_NOTIFICATION_SECRET=<hmac-sha256-secret>
```
The HMAC secret is set in your YooMoney wallet under HTTP-notifications settings.

**YooKassa** (enabled by default):
```env
DOTENV_TGBOT_PAYMENTS_YOOKASSA_SHOP_ID=<shop-id>
DOTENV_TGBOT_PAYMENTS_YOOKASSA_SECRET_KEY=<secret-key>
```

To disable a provider, set `DOTENV_TGBOT_PAYMENTS_YOOMONEY_ENABLED=false` or `DOTENV_TGBOT_PAYMENTS_YOOKASSA_ENABLED=false`. At least one must remain enabled.

### 4. (Optional) Expose the webhook listener

The bot runs an `aiohttp` server on port 8080 for inbound webhooks. **This step is optional** — the bot works without any public endpoint thanks to a built-in APScheduler reconciler that polls each payment provider every 2 minutes for still-pending payments. Exposing the listener over HTTPS only adds:

- **Faster payment confirmation** — webhooks deliver near-instantly; without them a payment is confirmed within up to ~2 minutes (the reconciler interval).
- **Remnawave torrent-blocker notifications** — these are push-only (no reconciler fallback). Without an exposed `/webhook/remnawave` endpoint, users will not receive torrent-block warning messages.
- **Subscription link refresh after revoke** — when a subscription is revoked in the panel, its link changes; the `user.revoked` event updates the link stored in the bot. Without the webhook the bot keeps showing the old, dead link.

If instant confirmation, torrent notifications and link refresh after revoke are not important to you, **skip to step 5** and rely on the reconciler.

To expose the listener, terminate TLS with one of:

**Option A — built-in Caddy reverse proxy** (automated TLS via Let's Encrypt, recommended for simple setups):
```env
DOTENV_CADDY_DOMAIN=vpn.example.com
DOTENV_CADDY_ACME_EMAIL=you@example.com
```
Start with the `with-reverse-proxy` Compose profile (see step 6).

**Option B — external nginx / Caddy on a separate host**: configure your proxy to forward `POST /webhook/*` and `GET /health` to `127.0.0.1:8080`. For LAN-accessible bind use `DOTENV_TGBOT_WEBHOOK_HOST_BIND=<lan-ip>:8080`.

After configuring your proxy, register the webhook URLs in each provider's dashboard:
- YooMoney: `https://vpn.example.com/webhook/payment/yoomoney`
- YooKassa: `https://vpn.example.com/webhook/payment/yookassa`

For Remnawave events, also set the shared secret (when empty, the `/webhook/remnawave` route is not mounted) and make sure the panel delivers `torrent_blocker.report` and `user.revoked` events to it:
```env
DOTENV_TGBOT_REMNAWAVE_WEBHOOK_SECRET=<hmac-sha256-secret>
```

### 5. (Optional) Enable fiscalization
For self-employed direct income registration with ФНС via «Мой налог»:
```env
DOTENV_TGBOT_PAYMENTS_FISCALIZATION_ENABLED=true
DOTENV_TGBOT_PAYMENTS_FISCALIZATION_PROVIDERS_YOOKASSA=true
DOTENV_TGBOT_PAYMENTS_FISCALIZATION_PROVIDERS_YOOMONEY=true
DOTENV_TGBOT_PAYMENTS_FISCALIZATION_SEND_RECEIPT=true
DOTENV_TGBOT_PAYMENTS_FISCALIZATION_MOY_NALOG_INN=<12-digit-INN>
DOTENV_TGBOT_PAYMENTS_FISCALIZATION_MOY_NALOG_PASSWORD=<lknpd-password>
```

### 6. Launch

Without Caddy (simple):
```bash
docker compose --env-file .env --env-file .env.local up -d --build && docker compose logs -f
```

With built-in Caddy:
```bash
docker compose --env-file .env --env-file .env.local --profile with-reverse-proxy up -d --build && docker compose logs -f
```

### 7. Sync Remnawave squads and configure pools

Sync on first setup and after panel changes. Run without `--apply` to preview.

```bash
python3.12 -m venv .venv && .venv/bin/pip install asyncpg remnawave-api==2.8.1
POSTGRES_HOST=127.0.0.1 POSTGRES_PORT=54320 \
  POSTGRES_USER=ksivpn-tgbot POSTGRES_PASSWORD='<password>' POSTGRES_DB=ksivpn-tgbot \
  REMNAWAVE_BASE_URL=https://panel.example.com REMNAWAVE_TOKEN='<token>' \
  .venv/bin/python scripts/sync_remnawave_squads.py --apply
```

First time all squads have empty `pool_ids`. You need to assign pools by UUID.  Older databases require [migration 016](postgres/migrations/016_remnawave_squad_pools.sql) first.

```sql
SELECT name, squad_uuid, pool_ids, is_active, is_assignable FROM remnawave_internal_squads;
BEGIN;
UPDATE remnawave_internal_squads SET pool_ids = '{1}' WHERE squad_uuid IN ('<basic-01-uuid>', '<bypass-01-uuid>');
UPDATE remnawave_internal_squads SET pool_ids = '{2}' WHERE squad_uuid IN ('<basic-02-uuid>', '<bypass-02-uuid>');
UPDATE remnawave_internal_squads SET pool_ids = '{1,2}' WHERE squad_uuid = '<shared-uuid>'; -- optional
COMMIT;
```

The bot picks one eligible pool uniformly and assigns all its squads. Every member must be active and assignable. With no eligible pools, new users get no squads. Fix their assignments manually in Remnawave.

### 8. (Optional) Enable the «Telegram only» grace period

After a paid subscription expires, users keep Telegram access for 3 days by default. Renewal restores their previous squads. Older databases require [migration 014](postgres/migrations/014_clients_remnawave_grace.sql).

1. Create a host and inbound with sniffing enabled. Route `geoip:telegram` and `geosite:telegram` to `DIRECT` and block everything else.
2. Add the inbound to every regular squad. Create a grace squad with just this inbound.
3. Sync as in step 7 and exclude the grace squad from all pools.

```sql
UPDATE remnawave_internal_squads SET is_assignable = FALSE, pool_ids = '{}' WHERE squad_uuid = '<grace-squad-uuid>';
```

Set `DOTENV_TGBOT_REMNAWAVE_GRACE_ENABLED=true` and `DOTENV_TGBOT_REMNAWAVE_GRACE_INTERNAL_SQUAD_UUID`, then restart the bot. See [grace settings](#remnawave-panel) for duration and the optional external squad.

### 9. Configure subscriptions and promo codes
Edit subscription plans, promo codes and referral settings directly in PostgreSQL. The schema is initialized from [`postgres/initdb/001_init_schema.sql`](postgres/initdb/001_init_schema.sql) with example rows — update the `subscriptions` table to match your pricing.

## Environment variables

All variables are set in `.env` (defaults) or `.env.local` (your secrets and overrides). Variables in the **Required** column must be provided for the bot to start.

### Bot & general
| Environment variable | Default value | Required | Purpose |
|---|---|:---:|---|
| `DOTENV_TGBOT_BOT_TOKEN` | `""` | Yes | Telegram bot token from BotFather |
| `DOTENV_TGBOT_ADMIN_ID` | `""` | Yes | Numeric Telegram user ID of the administrator |
| `DOTENV_TGBOT_LOCALIZATION_LANGUAGE` | `en` | No | Interface language: `ru` or `en` |
| `DOTENV_TZ` | `Europe/Moscow` | No | Container timezone (libc, logs, PostgreSQL, APScheduler) |
| `DOTENV_TGBOT_ENV` | `default` | No | Dynaconf environment (`ENV_FOR_DYNACONF`) |
| `DOTENV_TGBOT_IMAGE` | `ksivpn-tgbot` | No | Bot Docker image name |
| `DOTENV_TGBOT_TAG` | `local` | No | Bot Docker image tag |
| `DOTENV_TGBOT_PROXY_ENABLED` | `false` | No | Enable SOCKS5 proxy for the Telegram API |
| `DOTENV_TGBOT_PROXY_URL` | `""` | No | SOCKS5 proxy URL (required when proxy enabled) |

### Remnawave Panel
| Environment variable | Default value | Required | Purpose |
|---|---|:---:|---|
| `DOTENV_TGBOT_REMNAWAVE_BASE_URL` | `""` | Yes | Remnawave Panel base URL |
| `DOTENV_TGBOT_REMNAWAVE_TOKEN` | `""` | Yes | Remnawave Panel API token |
| `DOTENV_TGBOT_REMNAWAVE_CADDY_TOKEN` | `""` | No | Optional Caddy auth token for the panel |
| `DOTENV_TGBOT_REMNAWAVE_WEBHOOK_SECRET` | `""` | No | HMAC-SHA256 secret for inbound panel webhooks; empty = `/webhook/remnawave` route disabled |
| `DOTENV_TGBOT_REMNAWAVE_GRACE_ENABLED` | `"false"` | No | «Telegram only» grace period after a paid subscription expires |
| `DOTENV_TGBOT_REMNAWAVE_GRACE_DAYS` | `"3"` | No | Grace period length in days (1–30) |
| `DOTENV_TGBOT_REMNAWAVE_GRACE_INTERNAL_SQUAD_UUID` | `""` | When grace enabled | Internal squad with only the Telegram-only inbound; replaces the user's regular squads for the grace period |
| `DOTENV_TGBOT_REMNAWAVE_GRACE_EXTERNAL_SQUAD_UUID` | `""` | No | External squad applied for the grace period only (Happ announce / profile title) |
| `DOTENV_TGBOT_REMNAWAVE_REMINDER_FIRST_CONNECTION_ENABLED` | `"true"` | No | Remind new clients who activated a subscription but never connected to the VPN |
| `DOTENV_TGBOT_REMNAWAVE_REMINDER_FIRST_CONNECTION_DELAY` | `'["2d"]'` | No | One reminder per item, each counted from subscription activation; `d`/`h`/`m` tokens, e.g. `'["3d 5h", "1h 3m", "5m"]'`. Applies to activations after a restart |

### Database (PostgreSQL & Redis)
| Environment variable | Default value | Required | Purpose |
|---|---|:---:|---|
| `DOTENV_POSTGRES_PASSWORD` | `ksivpn-tgbot` | No | PostgreSQL password (change for production) |
| `DOTENV_REDIS_PASSWORD` | `ksivpn-tgbot` | No | Redis password (change for production) |
| `DOTENV_POSTGRES_USER` | `ksivpn-tgbot` | No | PostgreSQL user |
| `DOTENV_POSTGRES_DB` | `ksivpn-tgbot` | No | PostgreSQL database name |
| `DOTENV_POSTGRES_IMAGE` | `postgres` | No | PostgreSQL Docker image |
| `DOTENV_POSTGRES_TAG` | `17.9-alpine3.23` | No | PostgreSQL image tag |
| `DOTENV_POSTGRES_PORT` | `54320` | No | Host port mapped to PostgreSQL `5432` |
| `DOTENV_TGBOT_REDIS_FSM_PREFIX` | `ksivpn_aiogram_fsm` | No | Redis key prefix for aiogram FSM storage |

### Payments
At least one provider must be enabled and fully configured.

| Environment variable | Default value | Required | Purpose |
|---|---|:---:|---|
| `DOTENV_TGBOT_PAYMENTS_YOOMONEY_ENABLED` | `true` | No | Enable the YooMoney provider |
| `DOTENV_TGBOT_PAYMENTS_YOOMONEY_TOKEN` | `""` | No | YooMoney wallet OAuth token (required when YooMoney enabled) |
| `DOTENV_TGBOT_PAYMENTS_YOOMONEY_NOTIFICATION_SECRET` | `""` | No | HMAC-SHA256 secret from YooMoney HTTP-notifications (required when YooMoney enabled) |
| `DOTENV_TGBOT_PAYMENTS_YOOKASSA_ENABLED` | `true` | No | Enable the YooKassa provider |
| `DOTENV_TGBOT_PAYMENTS_YOOKASSA_SHOP_ID` | `""` | No | YooKassa shop ID (required when YooKassa enabled) |
| `DOTENV_TGBOT_PAYMENTS_YOOKASSA_SECRET_KEY` | `""` | No | YooKassa secret key (required when YooKassa enabled) |
| `DOTENV_TGBOT_PAYMENTS_RETURN_URL` | `https://t.me/ksiVPN_bot` | No | Where the gateway redirects after payment (set to your bot link) |
| `DOTENV_TGBOT_PAYMENTS_TEST_USER_IDS` | `[]` | No | JSON list of Telegram IDs that pay `TEST_PRICE` |
| `DOTENV_TGBOT_PAYMENTS_TEST_PRICE` | `2` | No | Per-30-day reference price (₽) for test users |

### Fiscalization («Мой налог»)
| Environment variable | Default value | Required | Purpose |
|---|---|:---:|---|
| `DOTENV_TGBOT_PAYMENTS_FISCALIZATION_ENABLED` | `false` | No | Master kill-switch for ФНС income registration |
| `DOTENV_TGBOT_PAYMENTS_FISCALIZATION_PROVIDERS_YOOMONEY` | `false` | No | Fiscalize YooMoney payments |
| `DOTENV_TGBOT_PAYMENTS_FISCALIZATION_PROVIDERS_YOOKASSA` | `false` | No | Fiscalize YooKassa payments |
| `DOTENV_TGBOT_PAYMENTS_FISCALIZATION_SEND_RECEIPT` | `false` | No | Include the receipt print URL in the user's payment message |
| `DOTENV_TGBOT_PAYMENTS_FISCALIZATION_MOY_NALOG_INN` | `""` | No | 12-digit ИНН (required when fiscalization enabled for a provider) |
| `DOTENV_TGBOT_PAYMENTS_FISCALIZATION_MOY_NALOG_PASSWORD` | `""` | No | ЛК НПД password (required when fiscalization enabled for a provider) |

### Webhook listener & Caddy
| Environment variable | Default value | Required | Purpose |
|---|---|:---:|---|
| `DOTENV_TGBOT_WEBHOOK_PORT` | `8080` | No | Port the aiohttp webhook server listens on |
| `DOTENV_TGBOT_WEBHOOK_HOST_BIND` | `127.0.0.1:8080` | No | Host-side bind for the port mapping (`[ip:]port`) |
| `DOTENV_CADDY_DOMAIN` | `""` | No | FQDN for ACME (required for the `with-reverse-proxy` profile) |
| `DOTENV_CADDY_ACME_EMAIL` | `""` | No | Let's Encrypt contact email (required for the `with-reverse-proxy` profile) |

## Usage
Now you can write to your bot and enjoy all its pre-installed features. You are free to play with functionality and database filling. Learn something new for yourself! 🎉  

## About ksiVPN project
🔥 **ksiVPN** — an independent open source project created by one person who is tired of constantly changing VPN services and watching ads for the sake of 512 Kb/s speed. The absence of unnecessary intermediaries and the use of open source software have allowed the project to offer a fast and stable VPN connection at a minimal cost for over four years.
