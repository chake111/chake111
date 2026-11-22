<picture>
  <source media="(max-width: 600px)" srcset="./assets/readme/hero-mobile.webp">
  <img src="./assets/readme/hero.webp" width="100%" alt="冯键怀 @chake111 — Java 后端为主的全栈工程师，核心技术栈 Spring Boot 3、Vue 3、并发防超卖与自动化测试">
</picture>

广西，中国 · 面向 Java 后端 / 全栈实习与校招岗位 · 以下项目均可一键运行，核心机制附源码与 ADR 链接。

## 代表作：愈爪宠物医院预约与在线问诊平台

[**yuzhua-pet-clinic**](https://github.com/chake111/yuzhua-pet-clinic) 面向宠物医院，覆盖分时段选号挂号、下单支付与医生图文问诊的完整业务闭环。后端基于 Spring Boot 3 与 MySQL，前端为 Vue 3，Docker Compose 一键启动，并发正确性由集成测试与压测脚本验证。

<img src="./assets/readme/ui-board.webp" width="100%" alt="愈爪平台实机界面：左为问诊室已读回执与建议到院就诊引导卡片，右为医生分时段选号与提交挂号">

*   **防超卖锁号**：`UPDATE ... WHERE remaining_slots > 0` 单条原子条件更新（依托 InnoDB 行级排他锁防超卖，无需应用层锁或显式 `SELECT ... FOR UPDATE`）；配套 Testcontainers 100 线程抢 20 号源并发集成测试与 k6 压测脚本（[`run-load.sh`](https://github.com/chake111/yuzhua-pet-clinic/blob/main/tools/load/run-load.sh)）。
*   **下单幂等与超时回收**：客户端带 `Idempotency-Key` 配合 `(user_id, idem_key)` 唯一索引防重放（[ADR 0010](https://github.com/chake111/yuzhua-pet-clinic/blob/main/docs/adr/0010-order-idempotency-key.md)）；30 分钟未支付定时清扫通过数据库租约防止重复回收（[ADR 0011](https://github.com/chake111/yuzhua-pet-clinic/blob/main/docs/adr/0011-scheduler-db-lease.md)）。
*   **实时问诊与会话安全**：原生 WebSocket 支持消息送达/已读回执与问诊内发送「建议到院」引导卡片（[`websocket/`](https://github.com/chake111/yuzhua-pet-clinic/tree/main/backend/src/main/java/com/yuzhua/websocket)）；`HandlerInterceptor` 路径前缀鉴权 + `@RequireRole` + `token_version` 改密即时失效历史 Token（[`security/`](https://github.com/chake111/yuzhua-pet-clinic/tree/main/backend/src/main/java/com/yuzhua/security)）。
*   **交付与可观测性**：200ms 慢 SQL 拦截器与可选 Prometheus/Grafana 观测栈，Docker Compose 一键启动，GitHub Actions 自动执行 `mvn verify` 与前端质量门禁（[`ci.yml`](https://github.com/chake111/yuzhua-pet-clinic/blob/main/.github/workflows/ci.yml)、[文档索引](https://github.com/chake111/yuzhua-pet-clinic/blob/main/docs/README.md)、[架构决策记录](https://github.com/chake111/yuzhua-pet-clinic/tree/main/docs/adr)、[实机截图集](https://github.com/chake111/yuzhua-pet-clinic/tree/main/docs/screenshots)）。

## 其他可一键运行的系统

*   [**cet4-platform**](https://github.com/chake111/cet4-platform)（CET-4 模拟考试平台）：接入 DeepSeek AI 写作/翻译评分（未配置密钥时按占位降级处理），配套完整 Vitest 前端单测套件。技术栈：`Spring Boot 3 · Vue 3 · MyBatis-Plus · MySQL · Redis · Docker Compose`。
*   [**drink-order**](https://github.com/chake111/drink-order)（饮品店点单系统）：Vant 用户端 H5 与 Element Plus 管理后台双前端分离，配套 `mvn verify` MySQL/Redis 集成测试。技术栈：`Spring Boot 3 · Vue 3 · MyBatis · Vant · Element Plus · MySQL · Redis · Docker Compose`。

## 工具箱

*   **语言**：Java (JDK 17) · SQL · JavaScript
*   **后端**：Spring Boot 3 · MyBatis-Plus · MyBatis · 原生 WebSocket · JWT (`HandlerInterceptor` + `@RequireRole`)
*   **前端**：Vue 3 · Vite · Pinia · Element Plus · Vant · ECharts
*   **数据与工程**：MySQL 8 · Redis · Testcontainers · k6 · Vitest · Docker Compose · GitHub Actions · Nginx · Prometheus / Grafana

## 联系

[qpalsd@foxmail.com](mailto:qpalsd@foxmail.com)
