# hrouter-wang

[English](README.md) | 简体中文 | [自动生成双语 API](docs/API.html)

纯 Wang 的 Gin 风格 HTTP 路由：按方法注册、`:param`、末尾 `*wildcard`、分组与注册时的中间件链。路由器返回处理器标识，由应用的 dispatcher 按顺序执行；不执行任意字符串代码，不启动 socket。

## 路由约定

- `Use` 为当前分组未来注册的路由增加中间件。`Group` 继承创建时父分组中间件的副本，共享路由表。注册时保存分组及路由中间件；`Lookup` 返回独立的链，广义中间件在前，业务处理器最后。应用必须按链执行并在拒绝时停止，已注册路由不受后续 Use 修改影响。
- `Handle`、`Add` 与各方法注册入口返回 bool；非法或同方法同形状重复路由拒绝。参数及通配符名使用标识符，不能重复，通配符只能位于尾部。最先不同的路径段按静态、参数、通配符依次优先；精确终点优先于能匹配空尾部的通配符。未命中时允许方法有序返回。
- 支持根相对目标及查询串，查询不参与路径匹配；单个尾部斜杠统一处理。拒绝重复分隔符、字面及编码点段、编码分隔符、控制字符、无效 UTF-8 和嵌套百分号编码。路由参数按原始编码返回，例如 `%E4%B8%AD`。应用必须使用同一身份作鉴权，不得再次解码后重新路由。不自动处理 HEAD/OPTIONS。
- `Router` 新增 `Middlewares` 字段，必须通过 `New` 和 `Group` 构造，避免裸类初始化。单所有者注册表，请勿直接修改内部路由或中间件列表。
- `Resources.wang` 只统计成功注册的资源路由；`ValidateRoutes` 检查重复或非法条目导致的数量不匹配。

## 验证与生成文档

```sh
wang test tests/HRouter.test.wang --strict -j 1
wang test tests/HRouter.test.wang --strict --native -j 1
wang test tests/Resources.test.wang --strict -j 1
wang test tests/Resources.test.wang --strict --native -j 1
wang run tools/GenerateApi.wang
```

Wang 1.0.9 macOS arm64：VM 和 Native 路由 6/6、资源 2/2。共 17 个 API 从源码函数签名及双语注释自动生成 HTML，重复生成一致。
