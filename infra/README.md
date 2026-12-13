# Hearthmere server foundation

The server starts on port `2567` and uses the same HTTP origin for the REST API,
Colyseus matchmaking, and WebSockets.

## Local modes

- `pnpm dev:server` uses the in-memory repository, local Colyseus presence, and
  development guest joins. It does not need Docker.
- `docker compose up --build` enables PostgreSQL durability plus Redis presence
  and matchmaking. On a fresh data volume PostgreSQL applies the ordered scripts mounted from
  `postgres/migrations/`, including retained save-v4/v5 columns, save v6, and
  the transactional turn command/outcome/import ledgers.
- Copy `infra/.env.example` into a secret-managed environment before any remote
  deployment. The included credentials are development-only.

Development magic links are returned as `devMagicLink` from
`POST /auth/request-link` and logged when `EXPOSE_DEV_MAGIC_LINKS=true`.
The [server setup](../apps/server/src/app.config.ts) wires a console sender.
With exposure disabled it throws a configuration error. Install a transactional
`MagicLinkSender` before deploying authentication and keep development URLs private.

## Protocol

- Room: `hearthmere`, maximum 50 clients, 30 Hz simulation, 20 Hz patches.
- Join options: `{ sessionToken?, characterId?, appearance? }`. Browser clients may instead
  rely on the signed `hm_session` HttpOnly cookie. Empty options are accepted
  only when `ALLOW_GUESTS=true`. Guest appearance is normalized and validated;
  authenticated joins always use the durable character appearance. Player state
  includes the bounded prototype cache fields `appearanceSignature` and
  `appearanceJson`.
- The [room](../apps/server/src/rooms/HearthmereRoom.ts) handles `input`, `travel`
  and `action`. Actions receive `action_ack` with the authoritative server tick.
- Authenticated characters can start or join an encounter, submit a plan and
  withdraw. The handlers are `turn_encounter_start`, `turn_encounter_join`,
  `turn_plan` and `turn_withdraw`. Use `turn_event_cursor` for event recovery.
  The room also accepts `ecology_proof_start` and `ecology_proof_action`.
- Authenticated `GET /bootstrap` advertises protocol 2 and save schema 6.
  Routes also include `POST /auth/request-link`, `GET /auth/verify`,
  `GET /characters`, `POST /characters` and `POST /characters/:characterId/import-legacy-v3`.
- Check liveness at `/health/live`, readiness at `/health/ready` and metrics at `/metrics`.

Click travel resolves through the canonical Hearthmere navigation projection,
rejects collider/out-of-nav destinations and blocked paths, and follows its
validated waypoint sequence. Direct movement is checked against the same
walkability data; client coordinates never bypass the room's authority checks.

## Verify the affected runtime

Run `pnpm test:server` and `pnpm test:network` at the repository root for
authority or persistence changes. Use `pnpm test:browser-network` for the
browser connection. The static [Sill Yard](../docs/SILL-YARD.md) runs separately.
Its equipment, training and expedition saves have their own [progression rules](../docs/YARD-STATS.md).
A gallery fight cannot verify a Colyseus message or a PostgreSQL migration.
