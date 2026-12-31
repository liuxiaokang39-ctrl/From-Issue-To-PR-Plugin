# Python 日志规范

本文件仅在实现 Python 关键任务、需要编写日志时读取。非关键任务不强制引入日志。

## 选型

- **默认**：标准库 `logging`。
- **需要结构化日志时用 `structlog`**：需要字段化输出、JSON 落地、上下文绑定（request_id / trace_id）或统一事件命名时使用。
- **`structlog` 必须桥接 `logging`**：通过 `structlog.stdlib.LoggerFactory` 与 `structlog.stdlib.ProcessorFormatter` 接入标准库，全项目只保留一套 handler / formatter，禁止 structlog 直连输出形成第二条出口。
- 需要引入 `structlog` 时在 `pyproject.toml` / `requirements.txt` 中声明，并在任务报告中登记新增依赖及理由。

## 使用方式

- 模块级 logger，禁止使用 root logger 直接记录：

```python
import logging

logger = logging.getLogger(__name__)
```

- 惰性格式化：用 `%s` 占位符与参数，禁止 f-string 或 `+` 拼接进 `msg`：

```python
logger.info("order created, id=%s, amount=%s", order.id, order.amount)
```

- 禁止用 `print` 记录日志；`logging.basicConfig()` 只在进程入口调用一次，库代码禁止调用。
- 使用 `structlog` 时按事件名 + 关键字字段记录：

```python
import structlog

log = structlog.get_logger(__name__)
log.info("order_created", order_id=order.id, amount=order.amount)
```

## 覆盖范围

- 生命周期 / 初始化：记录启动、配置来源、关键依赖就绪与关闭；
- 业务状态：记录状态迁移前后的关键标识与结果，不只记录「成功 / 失败」；
- 外部交互：记录目标、耗时、结果与必要的请求标识；
- 异常处理：记录错误链、上下文与后续动作（重试、降级、放弃）。

## 错误日志

- 在 `except` 块内使用 `logger.exception(...)` 或 `exc_info=True` 记录完整堆栈；禁止只记录 `str(exc)`：

```python
except OrderStoreError as exc:
    logger.exception("failed to persist order, order_id=%s", order_id)
    raise
```

- 重新抛出时使用 `raise ... from exc` 保留异常链，禁止 `raise NewError(str(exc))` 丢失 cause；
- 同一错误在同一调用链上避免重复记录：在「处理并决定后续动作」的边界记录一次。

## 敏感信息

- 禁止记录密码、令牌、密钥、完整身份证号、银行卡号、手机号、邮箱等敏感信息；
- 必须脱敏或省略：手机号保留后四位、邮箱保留域名或首字符、令牌只记录前缀；
- `structlog` 下优先用 `structlog.processors.add_log_level` 等处理器统一处理，避免在事件字段中直接传入敏感值。

## 日志级别

- `error`：需要人工介入或导致流程失败的异常；
- `warning`：可恢复异常、降级、重试、非预期但可继续的状态；
- `info`：关键生命周期与业务状态迁移；
- `debug`：排障细节，默认不输出敏感信息。

## 检查清单

- [ ] 默认使用 `logging`，结构化场景使用 `structlog` 且已通过 `structlog.stdlib` 桥接为标准库单出口；
- [ ] 使用 `logging.getLogger(__name__)`，未使用 root logger 或 `print` 记录日志；
- [ ] 关键任务覆盖生命周期 / 初始化、业务状态、外部交互、异常处理四类场景；
- [ ] 使用 `%s` 惰性格式化，未用 f-string / `+` 拼接；
- [ ] 异常使用 `logger.exception` / `exc_info=True`，并用 `raise ... from` 保留异常链；
- [ ] 敏感信息已脱敏或省略。
