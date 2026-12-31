# C++ 日志规范

本文件仅在实现 C++ 关键任务、需要编写日志时读取。非关键任务不强制引入日志。

## 选型

- **默认使用 `spdlog`**（三方库）；通过包管理器（vcpkg / conan）或 `CMakeLists.txt` 的 `FetchContent` 引入并锁定版本，禁止把 spdlog 源码拷贝入仓。
- 需要引入依赖时在对应构建 / 依赖清单中声明，并在任务报告中登记新增依赖及理由。
- 异步 logger（`async_logger` / 异步 sink）本期不作硬性要求，仅在确有必要时启用。

## 统一 logger 入口

- 日志统一从项目封装的 logger 入口获取（如 `logging.h` 中的 `Logger& logger()`）；业务代码禁止直接 `spdlog::default_logger()`、`spdlog::get(...)` 或散落调用 `spdlog::info(...)` 等全局函数。
- logger 只在进程入口初始化一次（创建、`spdlog::register_logger`、设置级别与 sink）；模块内禁止各自初始化或重复添加 sink。
- 禁止用 `std::cout` / `std::cerr` / `printf` 记录日志。

## 使用方式

- 使用 spdlog 的 fmt 占位符与参数，禁止用 `+` 拼接消息：

```cpp
logger().info("order created, id={}, amount={}", order.id, order.amount);
```

- 占位符个数必须与参数个数一致；自定义类型需提供可用的 `fmt` 格式化支持。

## 覆盖范围

- 生命周期 / 初始化：记录启动、配置来源、关键依赖就绪与关闭；
- 业务状态：记录状态迁移前后的关键标识与结果，不只记录「成功 / 失败」；
- 外部交互：记录目标、耗时、结果与必要的请求标识；
- 异常处理：记录错误链、上下文与后续动作（重试、降级、放弃）。

## 错误日志

- 捕获异常时必须记录 `what()` 与业务上下文，禁止只打印一句「failed」：

```cpp
try {
    store.persist(order);
} catch (const std::exception& e) {
    logger().error("failed to persist order, id={}, error={}", order.id, e.what());
    throw;
}
```

- 错误码 / 返回值形式的失败同样要带上下文（业务标识、入参关键字段、目标对象）；
- 同一错误在同一调用链上避免重复记录：在「处理并决定后续动作」的边界记录一次。

## 敏感信息

- 禁止记录密码、令牌、密钥、完整身份证号、银行卡号、手机号、邮箱等敏感信息；
- 必须脱敏或省略：手机号保留后四位、邮箱保留域名或首字符、令牌只记录前缀；
- 对象输出前确认其格式化结果不含敏感字段；必要时显式逐字段输出。

## 日志级别

- `error`：需要人工介入或导致流程失败的异常；
- `warn`：可恢复异常、降级、重试、非预期但可继续的状态；
- `info`：关键生命周期与业务状态迁移；
- `debug` / `trace`：排障细节，默认不输出敏感信息。

## 检查清单

- [ ] 通过包管理器或 `FetchContent` 引入 `spdlog` 并锁定版本，未拷贝源码入仓；
- [ ] 业务代码统一从项目封装的 logger 入口取 logger，未直接使用 `spdlog::default_logger()` / `spdlog::get()` / 全局 `spdlog::info()`；
- [ ] logger 仅在进程入口初始化一次，未在各模块重复初始化或添加 sink；
- [ ] 使用 fmt 占位符与参数，未用 `+` 拼接，未使用 `std::cout` / `printf` 记录日志；
- [ ] 关键任务覆盖生命周期 / 初始化、业务状态、外部交互、异常处理四类场景；
- [ ] 错误日志含 `what()` 与业务上下文，敏感信息已脱敏或省略。
