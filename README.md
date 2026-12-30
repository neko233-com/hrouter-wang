# hrouter-wang

English | [简体中文](README-CN.md) | [Generated bilingual API](docs/API.html)

Gin-style pure Wang HTTP router: method routes, `:param`, terminal `*wildcard`, groups, and registration-time middleware chains. Handler identifiers are resolved by the router and executed by the caller's dispatcher; this library does not execute opaque handler strings or open sockets.

## Example

```wang
import "src/lib.wang" as HRouter;

fn main() {
    var root = HRouter.New();
    Assert(HRouter.Use(root, "recover"));
    var api = HRouter.Group(root, "/api");
    Assert(HRouter.Use(api, "auth"));
    Assert(HRouter.Handle(api, "GET", "/player/:id", "GetPlayer", ["rateLimit"]));
    var match = HRouter.Lookup(root, "GET", "/api/player/42?view=full");
    Assert(match.Found);
    AssertEq(match.Chain.Get(0), "recover");
    AssertEq(match.Chain.Get(1), "auth");
    AssertEq(match.Chain.Get(2), "rateLimit");
    AssertEq(match.Chain.Get(3), "GetPlayer");
    AssertEq(HRouter.Param(match, "id"), "42");
}
```

## Routing contract

- `Use` applies to future registrations in the current router/group. `Group` snapshots the parent's existing middleware and shares the route list. Route registration snapshots inherited and route-specific middleware. `Lookup` returns a detached chain, broad middleware first, route handler last. The application must execute them in order and stop on a middleware rejection. Existing registered routes are not retroactively changed.
- `Handle`, `Add` and method helpers now return bool; invalid registration or duplicate method/shape is rejected without insertion. Parameters and wildcard names are identifiers; repeated names and nonterminal wildcard patterns are rejected. Static segment > parameter > wildcard at the earliest differing segment; exact terminal route wins over zero-length wildcard. Matching does not depend on declaration order. Other allowed methods are returned in sorted order on miss.
- Root-relative request targets may include a query, which is not used for path matching. A single trailing slash is normalized. Reject repeated separators, literal or encoded dot-segments, escaped separators, decoded controls, invalid UTF-8 and nested percent escapes. Parameters are returned raw, not decoded: e.g., `%E4%B8%AD`. Applications must use this same route identity for authorization, and must not decode a target again and redispatch. No automatic HEAD/OPTIONS handling.
- `Router` is now a nominal operation-only interface; construct with `New` and `Group`. Raw class literals and direct fields (`Routes`, `Prefix`, `Middlewares`, etc.) are no longer supported. Use `RouteCount`, `Lookup`, `Use`, `Group` and `NoRoute`. The implementation retains its shared registry through `Rc`, including after a parent goes out of scope.
- `Resources.wang` only counts successfully registered resource routes; its `ValidateRoutes` detects a count mismatch for duplicate or invalid entries.

## Test / Generate

```sh
wang test tests/HRouter.test.wang --strict -j 1
wang test tests/HRouter.test.wang --strict --native -j 1
wang test tests/Resources.test.wang --strict -j 1
wang test tests/Resources.test.wang --strict --native -j 1
wang run tools/GenerateApi.wang
```

Wang 1.0.9 macOS arm64: router 6/6, resource 2/2 in both VM and native. Seventeen API signatures from the router and resource helper now generate bilingual HTML deterministically.

## Indexed routing (Wang 1.0.10)

Registration compiles each pattern once: literal paths use an exact method +
path lookup, shape duplicates are indexed, and dynamic routes retain parsed
segments, ranks and parameter names. A literal hit returns directly; dynamic
candidates are checked without creating a Match or parameter map per route.
Only the winner materializes captures and a detached middleware chain. On a
miss, matching literal paths and dynamic routes contribute unique allowed
methods in sorted order. Dynamic fallback is still a scan, not a radix trie;
no throughput or allocation-profile benchmark is claimed.

Bounds: 16,384 routes per shared registry, 128 distinct methods, 32-byte
method token, 8 KiB pattern, 16 KiB request target (including query), 128 path
segments, 128-byte parameter name, 512-byte handler identifier, and 64
middleware entries per route (plus the handler). Invalid registration
returns false before index insertion. Oversized/invalid targets use the
existing miss/fallback behavior. Register on one owner before serving;
concurrent registration/lookup is not a synchronization contract.

The public operation-only `Router` interface exposes no concrete fields. The
module-private implementation retains the shared `Rc` registry without a
global handle table; normal checked external code cannot reach its fields or
construct/cast to the concrete type. This is an API boundary, not a security
sandbox against arbitrary reflection/unsafe code. The top-level routing API
and resource helper remain unchanged.

Exact Wang 1.0.10 macOS arm64 compiler SHA-256
`35f2e625b11b2976bb646ea1b2ea1d656bec898b7ce970b9dbd0c335d49573df`:
strict package/router/resource consumer checks, routing VM/native 9/9 each,
resource VM/native 2/2 each, six external field/type/construct/cast compile
rejections plus one valid consumer. Reproduce the boundary with
`WANG_GATE_COMPILER=wang python3 -B integration/CheckOpaqueRegistry.py`.
Resource test uses the existing dependency resolution; no cold exact package
acquisition, cross-platform, threading, HTTP network or performance claim.

Current canonical `HRouter` / `WangJson` graph: exact WangJson `773cb30ac82968053c8108b3193bffce6f522b84`, v3 lock SHA256 `3155c07b47b5c0640de7a5e69bd1ce36d844145d029ff725d820ff1d7138c5e9`, current primary compiler `1975465df82c`, CWANG=0 strict ownership and 11/11 source VM router/resource tests; no server or external endpoint.
