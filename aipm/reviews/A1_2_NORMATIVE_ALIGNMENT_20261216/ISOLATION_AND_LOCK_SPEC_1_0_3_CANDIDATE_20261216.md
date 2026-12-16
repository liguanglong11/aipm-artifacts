# AIPM M2.1 — Isolation & Lock Specification

> **REVIEW CANDIDATE — NOT LANDED — NOT EFFECTIVE**
> This complete 1.0.3 successor candidate integrates the accepted doctor-lock errata text exactly; no other clause changed.

| 字段 | 值 |
| --- | --- |
| 文档版本 | **1.0.3-review-candidate（review candidate based on 1.0.2 + ISO-1.0.2-DOCTOR-LOCK-ERRATA-01）** |
| 状态 | 设计冻结候选；**未实现、未执行测试**；A1 **NOT AUTHORIZED**；待独立审计 |
| 日期 | 2026-12-16（Asia/Shanghai） |
| 上游 | A0.4.10 §7、A0.4.11 §4/§5、A0.4.12 §3 |
| 权威 | 本文件是 **旧/新隔离、离线迁移与锁协议**的唯一规范来源 |
| 变更依据 | `docs/reviews/A1_G2_ISO_WAL_FINAL_CHANGE_PACKAGE_R8.md`（base 1.0.2）；accepted design decision 2026-12-16: `ISO-1.0.2-DOCTOR-LOCK-ERRATA-01`（candidate only; no landing authorization） |

> **当前状态**：A1 尚未获得执行授权；OP-0 未启动；未获取双锁；未执行句柄检查、MSP、正式备份或 Migration。本文件中的 OP/ISO 是未来协议，不是已执行记录。

---

## 1. 离线迁移协议（OP-0…OP-7）

| 阶段 | 内容 | 验证 |
| --- | --- | --- |
| OP-0 | 维护窗口：停写、通知、回滚截止 | 运维记录 |
| OP-1 | 停止旧服务：SIGTERM → 超时升级；确认退出 | legacy lock 可获取（权威）；端口拒绝（权威）；进程扫描（辅助） |
| OP-2 | 隔离旧 CLI：移除旧安装/入口、PATH 重定向、无 cron/脚本 | 路径检查（已知位置）；确认（人工） |
| OP-3 | 执行 ISO-1…ISO-5 前置隔离检查 | 见 §3 |
| ISO-7 | **实际获取双锁：legacy → db**；第二个失败释放第一个并中止 | flock |
| OP-4 | 双锁持续持有：自 ISO-7 获取起，覆盖 OP-4.1、OP-5A/5B/5C、ISO-8；不重复获取 | flock |
| OP-4.1 | 句柄 Gate：按 §4 检查 DB、`-wal`、`-shm`；当前未授权/未执行；未来 H-1…H-7 未完成时条件性 BLOCKED | §4 |
| OP-5A | MSP：读检查 + 写能力检查；不写业务数据/DDL/DML，但可能创建 `-shm/-wal`；必须在 legacy+db 双锁内 | MIGRATION_ARCHITECTURE_SPEC |
| OP-5B | ISO-6：在 EX 双锁内生成并校验 **A1.3-PROD-BACKUP**；失败保留 tmp、释放锁、中止；禁止 0002a | WAL_BACKUP_SPEC §1 |
| OP-5C | 逐 revision Migration（0002a–0002d）；每 revision 独立提交；当前失败只回滚当前未提交事务，前序已提交保留；停止后续；仍持锁检查实际 `alembic_version`/head/表集合并记录；不自动恢复；**成功时继续持有双锁进入 ISO-8；失败时按 F6 释放，成功路径不得释放** | MIGRATION_ARCHITECTURE_SPEC §2/§6 |
| ISO-8 | 新包就位、入口重定向检查（不启动服务）；**迁移进程仍持有双锁** | §3 |
| OP-4R | ISO-8 通过后释放双锁 | flock |
| OP-6 | 新服务立即启动并获取双锁（legacy→db）；G0–G9 全过 + smoke 后才开放端口；锁获取/Gate 失败立即退出，不重试、不自动修复 | 门禁 |
| OP-7 | 旧包保持移除；旧版本禁止重启；快照保留 | 运维记录 |

## 2. 双锁与 handoff

| 锁 | 路径 | 使用者 |
| --- | --- | --- |
| legacy_lock | `home/aipm.lock` | 旧服务；新服务/迁移也持有以阻止旧代码 |
| db_lock | `<db>.lock` | 新服务/迁移/维护（权威） |

- 顺序固定：legacy → db；第二个失败释放第一个。
- **doctor 锁边界**：
  - `doctor --env`（纯环境/配置检查，不访问数据库）：不获取数据库锁。
  - `doctor --db`（任何实际读取数据库的检查）：必须在打开 SQLite 连接前
    获取适用的 AIPM 数据库应用层锁；只读连接不构成豁免。
  - 若 doctor 不获取锁，则不得访问数据库；其输出不得作为 Gate、备份、
    Migration 或恢复的依据，并必须标注为非权威诊断。
- 备份、Migration、恢复和普通 DB 操作仍按本 ADR 及正式锁规范执行。
  ADR-064 只提供 `lock_path`，不定义锁顺序。
- 旧 CLI（M1.1）不取锁，**锁不能阻止它**；只能包移除 + 维护窗口 + ISO-3/4 + OP-7。
- 迁移进程持锁范围：ISO-7 获取起，覆盖 OP-4.1、OP-5A、OP-5B、OP-5C、ISO-8；ISO-8 通过后 OP-4R 释放。
- **成功路径固定**：OP-5C 成功后迁移进程仍持有 legacy+db 双锁 → ISO-8 → OP-4R 释放 → OP-6 新服务重新获取；禁止在 Migration 成功后提前释放，禁止 ISO-8 在释放后执行。
- **handoff 是 release-then-acquire**：迁移进程释放后，新服务立即启动并获取同一双锁。两个独立进程使用 flock 时存在短暂非原子窗口；H1 已接受，由维护窗口、旧服务停止、旧 CLI/旧包隔离及其他 DB 访问禁令约束。**不得声称原子或零窗口交接。**
- 新服务获取双锁失败：**进程立即退出；端口不开放；不自动重试、不自动修复**。G0–G9 未全部通过同样不得开放端口。
- 不引入同进程锁继承、fd 继承、新锁类型或新协议。

**H1–H5（已批准治理方向）**：H1 release-then-acquire 短暂窗口；H2 新服务双锁失败即退出/端口关闭；H3 ISO-8 在双锁释放前完成；H4 MSP 必须持有 legacy+db 双锁；H5 MSP 失败不得盲目删除 `-wal/-shm`。

## 3. ISO Gate

| 执行序 | Gate | 检查/动作 | 阶段 |
| --- | --- | --- | --- |
| 1 | ISO-1 | legacy lock 可获取 | OP-3 |
| 2 | ISO-2 | 端口拒绝连接 | OP-3 |
| 3 | ISO-3 | 旧安装路径不存在 | OP-3 |
| 4 | ISO-4 | 旧 CLI 进程扫描（辅助）+ 操作者确认 | OP-3 |
| 5 | ISO-5 | 维护窗口标记 | OP-3 |
| 6 | ISO-7 | **实际获取双锁：legacy → db** | OP-3 后 |
| 7 | ISO-6 | **A1.3-PROD-BACKUP 完成并校验** | OP-5B（MSP 后、Migration 前） |
| 8 | ISO-8 | 新包就位、入口重定向检查（不启动） | OP-5C 后、OP-4R 前 |

> ISO-6/ISO-7 编号为稳定标签，执行顺序以本表为准：**ISO-7 先于 ISO-6**；ISO-8 在 OP-5C 后、OP-4R 前，且迁移进程仍持有双锁；ISO-8 成功后才允许 OP-4R 释放。失败即中止；无绕过开关；扫描无输出不是安全证明。

## 4. 句柄 Gate（H-1…H-7）

### 4.1 当前状态

- 当前 **A1 NOT AUTHORIZED**；未启动 OP-0；未获取双锁；未执行句柄检查。
- 当前不存在已运行并失败的句柄 Gate，也不存在 PASS 判定。
- 未来若获独立执行授权并进入 OP-4.1，而 H-1…H-7 未全部完成、未具备可审计证据或未经正式 Human 批准，Gate **必须 BLOCKED**；这是条件性规则，不是已执行结果。

### 4.2 H-1…H-7（全部 OPEN）

| ID | 要求 | 状态 |
| --- | --- | --- |
| H-1 | 允许句柄与预期进程规则获正式批准 | **OPEN** |
| H-2 | `lsof`/`fuser` 存在及实际执行能力验证 | **OPEN** |
| H-3 | 权限与进程可见性验证 | **OPEN** |
| H-4 | DB、`-wal`、`-shm` 覆盖范围验证 | **OPEN** |
| H-5 | 输出解析、规范化及合并完整性验证 | **OPEN** |
| H-6 | 退出码语义验证 | **OPEN** |
| H-7 | 迁移/检查进程自身句柄处理规则获正式批准 | **OPEN** |

- 只有 H-1…H-7 全部完成、具备可审计证据并经正式 Human 批准，才允许启用候选算法；即使启用，也必须实际执行验证，**不得自动推导 PASS**。
- 不得新增 PID/FD 白名单或句柄豁免；不得笼统排除迁移进程、检查进程自身句柄。
- `lsof`/`fuser` 的存在、空输出、退出码或两者同时成功，均不能未经验证作为完整覆盖证明。
- 无法确认进程身份、路径、权限或输出完整性 → **fail closed**。

## 5. 备份证据边界

| 标识 | 用途 | 不得用于 |
| --- | --- | --- |
| A1.2 BK-01..06 | A1.2 fixture 能力认证 | A1.3 本次生产迁移备份证据 |
| **A1.3-PROD-BACKUP** | A1.3 本次正式迁移备份 | A1.2 fixture 结果 |
| **ISO-6** | 本次正式备份完成/校验 Gate | Gate 结果本身不是备份证据 |

- `A1.3-PROD-BACKUP` 是 R8 候选包定义的描述性标识，**不是既有正式规范编号**。
- 正式备份必须在 legacy+db 双锁内、MSP 通过后、Migration 前完成，依照 `WAL_BACKUP_SPEC`；不得用历史快照或 A1.2 fixture 结果替代。
- 备份失败必须阻止 0002a。
- MSP 失败后不得盲目删除 `-wal/-shm`；必须确认无活动连接后，按 `WAL_BACKUP_SPEC` 处理。
- BK-01..06 是否执行仍取决于 A1.2 自身授权、环境及前置条件；当前 **NOT EVALUATED / AUTHORIZATION REQUIRED**，不因句柄 Gate 自动判定。

## 6. 失败分支（F1–F9）

| 分支 | 触发 | 行为 |
| --- | --- | --- |
| F1 | ISO-1…ISO-5 前置检查失败 | 不获取锁；中止 |
| F2 | 双锁获取失败 | 释放已获取锁；中止 |
| F3 | 句柄 Gate 失败/无法确认 | 释放双锁；中止 |
| F4 | MSP 失败 | 释放双锁；不备份/不 Migration |
| F5 | ISO-6/A1.3-PROD-BACKUP 失败 | 保留 tmp；释放双锁；中止 |
| F6 | Migration 当前 revision 失败 | **仅失败路径**：只回滚当前未提交事务；停止后续；仍持锁检查实际状态并记录；随后释放；成功路径不得使用本分支 |
| F7 | ISO-8 失败 | 释放双锁；不启动服务 |
| F8 | 新服务获取双锁失败 | 进程退出；端口不开放；不重试/不自动修复 |
| F9 | G0–G9 失败 | 进程退出；端口不开放 |

> F1–F9 为 **9 个独立失败分支**。F6 的状态检查步骤（检查实际 `alembic_version`/head/表集合、记录、释放、恢复方式 OPEN）是同一分支的子步骤，不新增分支。

## 7. DB Path Resolver

`ResolvedDatabase`：`original_url, backend, path, parent, exists, memory, uri_mode, uri_params, read_only, immutable, base_dir, lock_path, connect_args`。

- 相对路径按 `base_dir`（home）解析，不按 cwd。
- symlink `resolve()`；URI 白名单；`:memory:` 服务/迁移拒绝；非 SQLite 拒绝。
- 锁与引擎连接参数只能来自同一对象。
- `Settings.db_path` 当前忽略 `database_url`，A1 必须替换。

## 8. 残余

- 直接 SQLite 访问、非协作进程、被复制的旧二进制：flock 无效。
- 同 UID 非恶意为接受边界；root/恶意进程不在威胁模型内。
- 句柄 Gate 不能证明未来无新进程；与维护窗口/停旧服务/双锁共同构成准入措施。

## 9. 状态与 OPEN

- **H1–H5**：已批准治理方向，本文不改变。
- **H-1…H-7**：全部 OPEN；句柄 Gate 未启用。
- **OPEN**：Migration 失败恢复、ISO-8 失败恢复、MSP side-file 清理与保留、handoff 失败恢复、A1.2 证据格式、ISO-8 部署语义、正式变更 ID/Manifest hash（已落地部分见正式变更记录）。
- **ADR-059/065**：仍 Candidate / NOT ACCEPTED。
- **A1**：NOT AUTHORIZED；本文件不是实施授权。
- 设计完成；Resolver/双锁/ISO Gate/句柄 Gate 未实现；L-01…L-08 未执行。
