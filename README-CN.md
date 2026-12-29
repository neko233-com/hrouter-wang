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

## 索引路由（Wang 1.0.10）

注册时预编译路由段、优先级及参数名；字面路径采用 method + path 精确索引，重复形状单独索引。字面命中直接返回；动态候选不再逐条构造 Match/参数 Map 或重新分割模式，只对最终命中生成参数和独立中间件链。未命中保持所有匹配方法去重、排序。动态候选仍扫描，不声明 radix trie 或吞吐量提升。

单共享表上限 16,384 路由、128 种 method（单项 32 字节）、模式 8 KiB、请求目标含 query 16 KiB、128 路径段、参数名 128 字节、处理器标识 512 字节、64 中间件（另加处理器）。拒绝无效注册且不修改索引。先单 owner 完成注册再服务；不是并发注册同步契约。

`Router` 改为仅操作的名义接口。`New`/`Group` 返回接口，内部非公开类型通过 Rc 持有共享表，无全局 handle 表；直接构造或访问过去的 `Routes`、`Prefix`、`Middlewares` 字段不再支持，改用 `RouteCount`/`Lookup`/`Use`/`Group`/`NoRoute` 等既有函数。正常静态检查调用者不能直接访问或转换内部类型，不是对任意反射/unsafe 的安全沙箱。

Wang 1.0.10 Mac arm64 精确编译器 SHA256 `35f2e625b11b2976bb646ea1b2ea1d656bec898b7ce970b9dbd0c335d49573df`：包/调用者严格所有权，路由 VM/native 各 9/9、资源各 2/2，外部字段/类型/构造/转换 6 个负例及 1 正常调用者。用 `WANG_GATE_COMPILER=wang python3 -B integration/CheckOpaqueRegistry.py` 复验。资源测试沿用已有依赖解析，未声明冷缓存、跨平台、并发/网络或性能验收。
