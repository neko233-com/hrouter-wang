# hrouter-wang

English | [简体中文](README-CN.md) | [Generated bilingual API](docs/API.html)

Gin-style pure Wang HTTP router: method routes, `:param`, terminal `*wildcard`, groups, and registration-time middleware chains. Handler identifiers are resolved by the router and executed by the caller's dispatcher; this library does not execute opaque handler strings or open sockets.

## Example

```wang
import "src/lib.wang" as hr;

fn main() {
    var root = hr.New();
    Assert(hr.Use(root, "recover"));
    var api = hr.Group(root, "/api");
    Assert(hr.Use(api, "auth"));
    Assert(hr.Handle(api, "GET", "/player/:id", "GetPlayer", ["rateLimit"]));
    var match = hr.Lookup(root, "GET", "/api/player/42?view=full");
    Assert(match.Found);
    AssertEq(match.Chain.Get(0), "recover");
    AssertEq(match.Chain.Get(1), "auth");
    AssertEq(match.Chain.Get(2), "rateLimit");
    AssertEq(match.Chain.Get(3), "GetPlayer");
    AssertEq(hr.Param(match, "id"), "42");
}
```

## Routing contract

- `Use` applies to future registrations in the current router/group. `Group` snapshots the parent's existing middleware and shares the route list. Route registration snapshots inherited and route-specific middleware. `Lookup` returns a detached chain, broad middleware first, route handler last. The application must execute them in order and stop on a middleware rejection. Existing registered routes are not retroactively changed.
- `Handle`, `Add` and method helpers now return bool; invalid registration or duplicate method/shape is rejected without insertion. Parameters and wildcard names are identifiers; repeated names and nonterminal wildcard patterns are rejected. Static segment > parameter > wildcard at the earliest differing segment; exact terminal route wins over zero-length wildcard. Matching does not depend on declaration order. Other allowed methods are returned in sorted order on miss.
- Root-relative request targets may include a query, which is not used for path matching. A single trailing slash is normalized. Reject repeated separators, literal or encoded dot-segments, escaped separators, decoded controls, invalid UTF-8 and nested percent escapes. Parameters are returned raw, not decoded: e.g., `%E4%B8%AD`. Applications must use this same route identity for authorization, and must not decode a target again and redispatch. No automatic HEAD/OPTIONS handling.
- `Router` gained a `Middlewares` field; construct with `New` and `Group`, not raw class literals. Single-owner registry, do not mutate internal route/middleware lists directly.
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
