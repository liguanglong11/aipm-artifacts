# Project Workbench handoff — AIPM-NAS-REVIEW-02

> 固定版本审查页。请只审查本页指向的 commit；分支名只是导航，不是版本依据。

| Field | Value |
|---|---|
| Project | AIPM |
| Repository | liguanglong11/aipm-artifacts |
| Round | AIPM-NAS-REVIEW-02 |
| Commit | `998956af2d527303232d67e3a1ad5c8a80269325` · [commit](https://github.com/liguanglong11/aipm-artifacts/commit/998956af2d527303232d67e3a1ad5c8a80269325) |
| Base | `ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182` · [compare](https://github.com/liguanglong11/aipm-artifacts/compare/ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182...998956af2d527303232d67e3a1ad5c8a80269325) |
| Branch | review-aipm-20261217-12-source-manifest-fixes |
| Mode | assessment — report-only; no source-code changes in this Round |
| Generated | 2026-12-18T06:43:23.155Z |

## Ask

请仅复审 AIPM-NAS-REVIEW-01 的补充评估（specifically，不需重审 Round01）：1) 当前实例 ServeConfig（/dsh 唯一 handler、AllowFunnel true、config SHA 27c11384…）与实际 Tailscale 1.104.7 源码 SetWebHandler 的等值路径才删除语义，是否足以支持先做经授权的 live canary？我们明确：这是 source-level evidence，不是 live mutation proof。2) P0 gates：ChatGPT 对新 /nas-delivery 路径实际公网 GET 未验证；live /dsh 共存/回滚 canary 未做；Human 实施授权未授予。3) 安全边界是否充分：仅 GET/HEAD、独立只读 docroot、禁止上传/删除、路径穿越和 symlink 防护（Caddy file_server 明确不 sandbox symlink；需 nginx disable_symlinks on from=$document_root 或硬性 no-symlink 检查）、关闭目录索引、日志脱敏、文件大小/资源限制、TLS 有效。4) 特别核对：必须用 tailscale funnel 而不是 tailscale serve（后者 SetFunnel false 会清 AllowFunnel[443] 并可能影响 /dsh）；绝不使用 serve/funnel reset；set-config 仅 services 层，不能还原本实例 node-level /dsh 配置。5) 请给 P0/P1/P2 findings 与是否具备实施条件的独立判断。

## This Round's changed files

| File | Change | Lines | Bytes | SHA-256 | Links |
|---|---|---:|---:|---|---|


## Change scope

- This Round's declared changes: **0** file(s) (table above).
- Cumulative base → commit delta: **512** file(s) — [compare](https://github.com/liguanglong11/aipm-artifacts/compare/ebf898a4ebdce6c8fc4a21d25b600ea71ecfc182...998956af2d527303232d67e3a1ad5c8a80269325). This includes earlier Rounds and is **not** this Round's change list.
- Mode: **assessment** — report-only; no source-code changes in this Round.

## Validation / checks

只读检查（未变更任何配置）：docker exec tailscale tailscale serve status --json 与 funnel status --json 均为 TCP 22→127.0.0.1:22, TCP 443 HTTPS true, Web host:443 Handlers 仅 /dsh→http://127.0.0.1:3080, AllowFunnel host:443 true；before/after SHA-256 均为 27c11384f5ab89e142f0552f17f626e3dba7db9154dff65252e26ee23523cf8b。v1.104.7 tag → commit cbc74fe48ef1b1649f69a4d9a602319427e25102，与容器 tailscale version commit 一致。TLS: Let's Encrypt, CN/SAN fnos-nas-1-2.tail2b10a6.ts.net, valid 2026-12-02 → 2027-03-02, verified true. serve/funnel get-config --all 只返回 {"version":"0.0.1"}（node-level 配置不在该格式）；set-config 仅服务层，不能还原 /dsh。未调用 set-config/clear/reset/off；未创建目录/服务；未新增入口/端口。state validate true true (after plan r3/current r6 update).

## Reply format

先写明确的 Verdict 字段（PASS / PASS_WITH_FINDINGS / FAIL），例如 `Verdict: PASS`。

只把**本轮新增** findings 写在 `## Findings` 区域；无新 findings 写 `No new findings.`。历史 Review、引用和已解决说明不要放进该区域。

- F-01: …（文件路径 + 行号）
- F-02: …

## Report files in this publication

| Layer | Report | SHA-256 |
|---|---|---|
| L1 | [L1.md](./L1.md) | `fb4ff2ee9a9e18dfab2802cfeaa52d6b105b51cd3546b33eab23c86ed791edcb` |
| L2 | [L2.md](./L2.md) | `62c1623c7f0226fff58c421b4d0ce1911874c37a8aed01b1d3743d433a6e86bb` |
| L3 | [L3.json](./L3.json) | `2204fe96c4f5329651c69b2e3dee8129af6524344c5afa3114f15f7c1e3f6224` |

These files are siblings of this page in the same Round directory. The displayed SHA-256 values are the fixed report hashes for this publication; use them to verify the files you read.
