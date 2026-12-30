---
name: hrouter-wang
description: "Use the checked exact-path and precompiled dynamic HTTP router with opaque shared registry, group middleware, and sorted method misses."
---

<!-- wang-library-agent-skill:v1 -->
# hrouter-wang

Use the exact package API, not a guessed standard-library equivalent.

- Package: `hrouter-wang`, manifest version `0.2.0`, entry `src/lib.wang`.
- Source revision: `41f6ed50ecf96d6bf31a7ea9eb04f8741eb49d9f` (reviewed source, not a release tag).
- Catalog source evidence: `not catalogued (not a runtime proof)` (historical proof may differ from the source revision).
- Declared dependency aliases: wjson. Preserve a checked lock and the configured shared cache.
- Read `wang.toml`, `src/lib.wang`, and `README.md` before implementing a consumer; exact signatures and limitations live there. Relative imports are case-sensitive.
- For a new consumer, the named-ref descriptor is `HRouter = { git = "https://github.com/neko233-com/hrouter-wang", branch = "main" }` under `[dependencies]`. Verify the resolved commit against the source you reviewed and retain its exact lock. Import with `import HRouter;`. Do not silently update an existing lock.

## Choose the API

`New`, `Group`, `Use`, `Handle`, `GET`, `POST`, `PUT`, `DELETE`, `NoRoute`, `Lookup`, `Param`, `RouteCount`

- Construct the public Router interface with New or Group; register before serving with Use/Handle (check bool) and Lookup by exact method/raw root-relative target. Use RouteCount, never inspect or mutate concrete fields.
- Literal paths use method+path index; dynamic rank matching preserves static > parameter > wildcard and returns detached captures and middleware chain. Run the returned ordered handler IDs in caller dispatcher and stop on middleware rejection.
- Misses return sorted unique Allowed methods; no automatic HEAD/OPTIONS. Params are raw exact percent-escaped strings; do not decode and redispatch after authorization.
- Use WANG_GATE_COMPILER=wang python3 -B integration/CheckOpaqueRegistry.py for external interface boundary. Resource helpers have existing wjson dependency; retain reviewed exact lock rather than updating by default.

## Boundaries

- Bounded single-owner startup registration: 16384 routes,128 methods,8KiB pattern/16KiB target,128 segments,64 middleware per route,512-byte handler; no concurrent mutation contract.
- No network listener, middleware execution, TLS/auth or radix/throughput claim; dynamic fallback scans compiled candidates. Operation-only interface is a checked API boundary, not arbitrary reflection/unsafe sandbox. Resource dependency cold acquisition not verified.

## Local validation

- Start with `wang check .`; run only the affected existing test group(s): `tests/HRouter.test.wang`, `tests/Resources.test.wang`.
- Example from repo root: `wang test tests/HRouter.test.wang --strict -j 1` and `wang test tests/HRouter.test.wang --strict --native -j 1`. These are commands, not new verification receipts. Use only the changed test group during development; use explicit synthetic/local service fixtures and remove only owned scratch processes/files.
- If the checked compiler or dependency rejects older syntax, migrate intentionally with tests; never disable ownership to hide a diagnostic. Do not claim TLS, live service, platform or production acceptance beyond actual evidence.

Current canonical `HRouter` / `WangJson` graph: exact WangJson `773cb30ac82968053c8108b3193bffce6f522b84`, v3 lock SHA256 `3155c07b47b5c0640de7a5e69bd1ce36d844145d029ff725d820ff1d7138c5e9`, current primary compiler `1975465df82c`, CWANG=0 strict ownership and 11/11 source VM router/resource tests; no server or external endpoint.
