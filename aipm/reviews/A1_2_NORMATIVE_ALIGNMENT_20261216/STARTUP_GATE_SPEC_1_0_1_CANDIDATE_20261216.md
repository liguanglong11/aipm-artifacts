# AIPM M2.1 — Startup Gate Specification

> **REVIEW CANDIDATE — NOT LANDED — NOT EFFECTIVE**
> This 1.0.1 successor candidate changes only the doctor-lock/Gate-evidence wording below; G0–G9 and other startup rules are unchanged.

| 字段 | 值 |
| --- | --- |
| 文档版本 | **1.0.1-review-candidate（review candidate based on 1.0.0；doctor-lock alignment）** |
| 状态 | 设计冻结候选；**门禁未实现、未执行测试**；待最终独立审计 |
| 日期 | 2026-12-16（Asia/Shanghai） |
| 上游 | A0.3.8 §6、A0.4.10 §2/§6、A0.4.11 §3/§5、A0.4.12 §5 |
| 权威 | 本文件是 **运行时启动门禁**的唯一规范来源 |
| 变更依据 | accepted design decision 2026-12-16: `ISO-1.0.2-DOCTOR-LOCK-ERRATA-01`; candidate only; no landing authorization |

---

## 1. 执行顺序（固定）

```text
G1 head == BUNDLED_HEAD
→ G0 表集合 == manifest[head]
→ G2 release_state active
→ G3 attempt verified
→ G4 schema fingerprint v2
→ G5 catalog checksum
→ G6 policy/state checksum
→ G7 system actor（25 字段 + 行）
→ G8 project schema_version
→ G9 audit chain
```

- 位置：lifespan 内、instance lock 之后、`yield` 之前；单连接只读；总超时 10s。
- 失败：抛异常 → 进程退出非 0 → **端口从未打开**。
- 不允许只读服务模式；`/healthz`/`/readyz` 在失败状态不存在；`/readyz` 503 不替代启动失败。

## 2. 检查定义

| Gate | 检查 | 失败码 |
| --- | --- | --- |
| G0 | 无残留 + 精确表名集合 | `gate_schema_tables` |
| G1 | `alembic_version` 单行 == BUNDLED_HEAD | `gate_head_missing/invalid/mismatch` |
| G2 | `system_release_state` 单行 active | `gate_release_state` |
| G3 | attempt verified | `gate_release_unverified` |
| G4 | fingerprint v2 == manifest | `gate_schema_fingerprint` |
| G5 | catalog version/checksum | `gate_catalog_checksum` |
| G6 | behavior/policy/state checksum | `gate_policy_*` |
| G7 | system actor 与 25 禁止字段 | `gate_system_actor` |
| G8 | `projects.schema_version == 2` | `gate_project_schema` |
| G9 | 审计链 seq/head/重算 | `gate_audit_chain` |

## 3. 热日志

- 每次 SQLite 打开前：`lstat(<db>-journal)`；非空 → `gate_hot_journal`，**不打开**。
- 打开后复检；出现即中止。竞争窗口无法完全消除（非协作进程）。

## 4. 版本矩阵

| 代码 | DB | 行为 |
| --- | --- | --- |
| M2.1 | 0002d | 通过 |
| M2.1 | 0001/0002a–c | G1 失败 |
| M2.1 | 未知 | G1 失败 |
| M1.1 | 0002d | **代码层无法阻断**（旧代码无门禁）；依赖包移除 + 锁 + 运维 |
| 不完整迁移 | 任意 | G0/G1 失败 |

## 5. CLI / MCP / doctor

- HTTP、MCP、迁移后校验、业务 CLI：G0–G9。
- `migrate` 前：MSP（源预检），**不是** Runtime G1。
- `doctor --env`（纯环境/配置检查，不访问数据库）：不获取数据库锁。
- `doctor --db`（任何实际读取数据库的 doctor 检查，包括 `doctor --read-only`）：必须在打开 SQLite 连接前获取适用的 AIPM 数据库应用层锁；只读连接不构成豁免。未取得锁不得访问数据库；其输出不得作为 Gate、备份、Migration 或恢复的依据，并必须标注为非权威诊断。
- `doctor --read-only`（在满足上述 `doctor --db` 锁要求后）：`mode=ro`、单快照；中间版本报 `incomplete_migration`；不修复、不服务。

## 6. 状态

设计完成；门禁未实现；G-01…G-20 测试未执行。
