# Java 日志规范

本文件仅在实现 Java 关键任务、需要编写日志时读取。非关键任务不强制引入日志。

## 选型

- **业务代码只写 SLF4J**：使用 `org.slf4j.Logger` / `org.slf4j.LoggerFactory`，业务代码禁止 import 或调用具体日志实现（如 `ch.qos.logback.*`）。
- **底层实现为 Logback**：`slf4j-api` 与 `logback-classic` 作为依赖声明在 `pom.xml` / `build.gradle` 中；Logback 只出现在依赖声明与 `logback.xml` 配置里，不进入业务代码。
- 需要引入依赖时在对应包管理清单中声明，并在任务报告中登记新增依赖及理由。

## 使用方式

- 每个类使用静态常量 logger，禁止在方法内重复创建：

```java
private static final Logger log = LoggerFactory.getLogger(OrderService.class);
```

- 使用参数化占位符 `{}`，禁止字符串拼接与 `String.format`：

```java
log.info("order created, id={}, amount={}", order.getId(), order.getAmount());
```

- 占位符个数必须与参数个数一致，禁止多传或漏传参数。
- 日志级别由 `logback.xml`（置于 `src/main/resources/`）或启动参数指定，禁止在业务代码中通过 API 动态改级别或添加 Appender。

## 覆盖范围

- 生命周期 / 初始化：记录启动、配置来源、关键依赖就绪与关闭；
- 业务状态：记录状态迁移前后的关键标识与结果，不只记录「成功 / 失败」；
- 外部交互：记录目标、耗时、结果与必要的请求标识；
- 异常处理：记录错误链、上下文与后续动作（重试、降级、放弃）。

## 错误日志

- 异常对象必须作为最后一个参数传入，以保留完整堆栈；禁止只记录 `e.getMessage()`：

```java
log.error("failed to persist order, orderId={}", orderId, e);
```

- 禁止 `e.printStackTrace()`；包装异常时保留 cause（`new BizException("...", e)`），不得吞掉原始异常；
- 同一错误在同一调用链上避免重复记录：在「处理并决定后续动作」的边界记录一次。

## 敏感信息

- 禁止记录密码、令牌、密钥、完整身份证号、银行卡号、手机号、邮箱等敏感信息；
- 必须脱敏或省略：手机号保留后四位、邮箱保留域名或首字符、令牌只记录前缀；
- 打印对象前确认其 `toString()` 不含敏感字段；必要时显式逐字段输出。

## 日志级别

- `error`：需要人工介入或导致流程失败的异常；
- `warn`：可恢复异常、降级、重试、非预期但可继续的状态；
- `info`：关键生命周期与业务状态迁移；
- `debug` / `trace`：排障细节，默认不输出敏感信息。

## 检查清单

- [ ] 业务代码只依赖 `org.slf4j`，未 import 或调用 Logback 等实现类；
- [ ] 关键任务覆盖生命周期 / 初始化、业务状态、外部交互、异常处理四类场景；
- [ ] 使用 `{}` 占位符，未用字符串拼接或 `String.format`；
- [ ] 错误日志把异常作为最后一个参数传入，保留堆栈且不含 `printStackTrace()`；
- [ ] 敏感信息已脱敏或省略；
- [ ] 日志配置集中在 `logback.xml`，未在业务代码中动态改级别或加 Appender。
