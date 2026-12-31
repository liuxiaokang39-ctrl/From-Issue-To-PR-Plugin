# Rust 日志规范

本文件仅在实现 Rust 关键任务、需要编写日志时读取。非关键任务不强制引入日志。

## 选型

- **默认**：`log` 门面 + `env_logger` 实现（`log` 提供宏，`env_logger` 在进程入口初始化）。
- **改用 `tracing`**：满足下列任一条件时使用 `tracing`——异步运行时（如 tokio 任务、跨 `await` 的调用链追踪）、需要结构化字段与 span、需要采样或多订阅者输出。
- 同一 crate 内只保留一种日志门面，禁止 `log` 与 `tracing` 在同一模块混用；既有 `log` 调用需与 `tracing` 共存时，启用 `tracing-log` 兼容层。

## 使用方式

- 统一使用日志宏：`trace!`、`debug!`、`info!`、`warn!`、`error!`；禁止用 `println!`、`eprintln!` 记录日志。
- `env_logger` 只在进程入口初始化一次（`env_logger::init()`），模块内禁止各自初始化。
- 优先使用结构化字段，而非拼接字符串：

```rust
use log::{error, info, warn};

info!("order created, id={}, amount={}", order.id, order.amount);
warn!("external call retry, attempt={}, endpoint={}", attempt, url);
```

- 使用 `tracing` 时跨函数追踪一个逻辑流程，优先用 `#[tracing::instrument]` 创建 span；日志量大或含敏感字段时用 `skip` 排除：

```rust
#[tracing::instrument(skip(request, store), fields(order_id = %request.order_id))]
async fn create_order(request: CreateOrderRequest, store: &Store) -> Result<Order, OrderError> {
    // ...
}
```

## 覆盖范围

- 生命周期 / 初始化：记录启动、配置来源、关键依赖就绪与关闭；
- 业务状态：记录状态迁移前后的关键标识与结果，不只记录「成功 / 失败」；
- 外部交互：记录目标、耗时、结果与必要的请求标识；
- 异常处理：记录错误链、上下文与后续动作（重试、降级、放弃）。

## 错误日志

- 记录错误时必须同时带错误链与上下文，禁止只打印一句「failed」：

```rust
error!("failed to persist order, order_id={}, error={}", order_id, err);
```

- 错误链应保留原始错误（`?`、`source()`、`thiserror` 的 `#[from]`），不得在日志中把错误压平成字符串后丢失来源；
- 同一错误在同一调用链上避免重复记录：在「处理并决定后续动作」的边界记录一次，向上返回时继续传递错误本身。

## 敏感信息

- 禁止记录密码、令牌、密钥、完整身份证号、银行卡号、手机号、邮箱等敏感信息；
- 必须脱敏或省略：手机号保留后四位、邮箱保留域名或首字符、令牌只记录前缀；
- 使用 `skip` / `skip_all` 排除包含敏感字段的参数与结构体；`Debug` 输出前确认其 `Debug` 实现不会带出敏感字段。

## 日志级别

- `error!`：需要人工介入或导致流程失败的异常；
- `warn!`：可恢复异常、降级、重试、非预期但可继续的状态；
- `info!`：关键生命周期与业务状态迁移；
- `debug!` / `trace!`：排障细节，默认不输出敏感信息。

## 检查清单

- [ ] 关键任务覆盖生命周期 / 初始化、业务状态、外部交互、异常处理四类场景；
- [ ] 默认使用 `log` + `env_logger`，仅在异步或结构化日志场景使用 `tracing`，未在同一模块混用两种门面；
- [ ] 未使用 `println!` / `eprintln!` 记录日志；
- [ ] 错误日志包含错误链与上下文；
- [ ] 敏感信息已脱敏或跳过；
- [ ] 日志级别与场景匹配，未在热路径输出过量日志。
