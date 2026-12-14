// EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION
// Phase 2E isolated B+ Split Store test broker. Unix-only macOS VM experiment.
// It is deliberately small and is not a production implementation.

import Foundation
import Security
import CryptoKit
import Darwin

let env = ProcessInfo.processInfo.environment
let storeRoot = env["B9_STORE_ROOT"] ?? "/Library/Application Support/AIPM-B9Test/store"
let targetPath = storeRoot + "/current/B9_TEST_TARGET.txt"
let adminUID: uid_t = uid_t(env["B9_ADMIN_UID"] ?? "501")!
let clientUID: uid_t = uid_t(env["B9_CLIENT_UID"] ?? "503")!
let testFaults = env["B9_TEST_ENABLE_FAULT"] == "1"
let serviceName = "com.aipm.b9.testbroker"

let fm = FileManager.default
let serial = DispatchQueue(label: "b9.testbroker.serial")

func stderrLog(_ s: String) { fputs("[broker] \(s)\n", stderr) }
func die(_ s: String) -> Never { fputs("[broker] FATAL \(s)\n", stderr); exit(1) }
func hex(_ d: Data) -> String { d.map { String(format: "%02x", $0) }.joined() }
func sha256(_ d: Data) -> String { hex(Data(SHA256.hash(data: d))) }
func randomHex(_ n: Int = 32) -> String {
    var b = [UInt8](repeating: 0, count: n)
    if SecRandomCopyBytes(kSecRandomDefault, b.count, &b) != errSecSuccess { die("SecRandom failed") }
    return b.map { String(format: "%02x", $0) }.joined()
}
func now() -> Int { Int(Date().timeIntervalSince1970) }
func canonical(_ obj: Any) -> Data {
    return (try? JSONSerialization.data(withJSONObject: obj, options: [.sortedKeys])) ?? Data()
}
func jsonData(_ obj: Any) -> Data { canonical(obj) }
func jstr(_ o: [String: Any], _ k: String) -> String? { o[k] as? String }
func makeDirs(_ paths: [String]) {
    for p in paths { if !fm.fileExists(atPath: p) { try? fm.createDirectory(atPath: p, withIntermediateDirectories: true) } }
}

// MARK: - low-level durable file helpers

func writeAll(_ fd: Int32, _ data: Data) {
    data.withUnsafeBytes { ptr in
        var off = 0
        while off < data.count {
            let n = write(fd, ptr.baseAddress!.advanced(by: off), data.count - off)
            if n <= 0 { perror("write"); exit(2) }
            off += n
        }
    }
}
func fsyncDir(_ path: String) {
    let fd = open(path, O_RDONLY)
    if fd >= 0 { _ = fsync(fd); close(fd) }
}
func durableWrite(_ data: Data, to path: String, mode: mode_t = 0o600) {
    let tmp = path + ".tmp-\(randomHex(8))"
    let fd = open(tmp, O_WRONLY | O_CREAT | O_EXCL, mode)
    if fd < 0 { perror("open tmp"); return }
    writeAll(fd, data); _ = fsync(fd); close(fd)
    if rename(tmp, path) != 0 { perror("rename"); unlink(tmp); return }
    fsyncDir((path as NSString).deletingLastPathComponent)
}
func readData(_ path: String) -> Data? { try? Data(contentsOf: URL(fileURLWithPath: path)) }
func readJSON(_ path: String) -> [String: Any]? {
    guard let d = readData(path), let o = try? JSONSerialization.jsonObject(with: d) as? [String: Any] else { return nil }
    return o
}
func writeJSON(_ obj: Any, to path: String) { durableWrite(jsonData(obj), to: path) }

// MARK: - audit

let auditDir = storeRoot + "/audit"
let auditFile = auditDir + "/audit.jsonl"
let auditStateFile = auditDir + "/head.json"
var auditSeq = 0
var auditHead = "GENESIS"
func loadAuditHead() {
    if let o = readJSON(auditStateFile) { auditSeq = (o["seq"] as? Int) ?? 0; auditHead = (o["hash"] as? String) ?? "GENESIS" }
}
func appendAudit(_ event: String, _ fields: [String: Any] = [:]) {
    auditSeq += 1
    var rec: [String: Any] = fields
    rec["seq"] = auditSeq; rec["event"] = event; rec["prev"] = auditHead
    let body = canonical(rec)
    let h = sha256(Data(auditHead.utf8) + body)
    rec["hash"] = h
    let line = canonical(rec) + Data("\n".utf8)
    let fd = open(auditFile, O_WRONLY | O_CREAT | O_APPEND, 0o600)
    if fd < 0 { perror("open audit"); return }
    writeAll(fd, line); _ = fsync(fd); close(fd); fsyncDir(auditDir)
    auditHead = h
    writeJSON(["seq": auditSeq, "hash": auditHead], to: auditStateFile)
}

// MARK: - certificate-like constraints

func safeRegularFile(_ path: String) -> Bool {
    var st = stat()
    if lstat(path, &st) != 0 { return false }
    return (st.st_mode & S_IFMT) == S_IFREG
}
func safeParent(_ path: String) -> Bool {
    let parent = (path as NSString).deletingLastPathComponent
    var st = stat()
    if lstat(parent, &st) != 0 { return false }
    if (st.st_mode & S_IFMT) != S_IFDIR { return false }
    return true
}
func allowedTarget(_ p: String) -> Bool {
    // Only the single hard-coded test target is allowed. Its parent must be a
    // real directory, not a symlink. All store ancestors are root/broker-only.
    if p != targetPath { return false }
    if !safeParent(p) { return false }
    if fm.fileExists(atPath: p) && !safeRegularFile(p) { return false }
    return true
}

// MARK: - grants

let grantDir = storeRoot + "/state/grants"
let journalDir = storeRoot + "/journal"
let tempDir = storeRoot + "/tmp"
let backupDir = storeRoot + "/backup"
let evidenceDir = storeRoot + "/evidence"
let stateDir = storeRoot + "/state"
let lockFile = stateDir + "/operation.lock"

let requiredRequestKeys = ["change_id","request_id","caller","target_path","operation","expected_pre_hash","expected_post_hash","expiration","nonce","idempotency_key","authorization_state","audit_reference"]

func validateRequest(_ r: [String: Any]) -> String? {
    for k in requiredRequestKeys where r[k] == nil { return "MISSING_\(k)" }
    for k in requiredRequestKeys { if (r[k] as? String) == nil { return "BAD_TYPE_\(k)" } }
    guard let op = r["operation"] as? String, op == "CREATE" || op == "UPDATE" else { return "BAD_OPERATION" }
    guard let tp = r["target_path"] as? String, allowedTarget(tp) else { return "BAD_TARGET_PATH" }
    guard let post = r["expected_post_hash"] as? String, post.count == 64, post.range(of: "^[0-9a-f]+$", options: .regularExpression) != nil else { return "BAD_POST_HASH" }
    let pre = r["expected_pre_hash"] as? String ?? ""
    if op == "CREATE" { if pre != "ABSENT" { return "CREATE_REQUIRES_ABSENT_PRE" } }
    else if pre.count != 64 || pre.range(of: "^[0-9a-f]+$", options: .regularExpression) == nil { return "BAD_PRE_HASH" }
    guard let expS = r["expiration"] as? String, let exp = Int(expS) else { return "BAD_EXPIRATION" }
    if exp <= now() { return "EXPIRED_REQUEST" }
    return nil
}

func grantPath(_ id: String) -> String { grantDir + "/\(id).json" }
func loadGrant(_ id: String) -> [String: Any]? {
    if id.range(of: "^[A-Za-z0-9_-]+$", options: .regularExpression) == nil { return nil }
    return readJSON(grantPath(id))
}

func auditFields(peer: NSXPCConnection, grantID: String, tx: String?) -> [String: Any] {
    var d: [String: Any] = ["peer_uid": Int(peer.effectiveUserIdentifier), "peer_pid": Int(peer.processIdentifier), "peer_asid": Int(peer.auditSessionIdentifier), "grant_id": grantID]
    if let t = tx { d["tx_id"] = t }
    return d
}

func acquireLock() -> Int32? {
    let fd = open(lockFile, O_RDWR | O_CREAT, 0o600)
    if fd < 0 { return nil }
    if flock(fd, LOCK_EX | LOCK_NB) != 0 { close(fd); return nil }
    return fd
}
func releaseLock(_ fd: Int32?) { if let fd = fd { _ = flock(fd, LOCK_UN); close(fd) } }

var blockState: [String: Any]? {
    if let o = readJSON(stateDir + "/blocked.json") { return o }
    return nil
}
func setBlocked(_ tx: String, _ reason: String) {
    writeJSON(["tx_id": tx, "reason": reason, "at": now()], to: stateDir + "/blocked.json")
    appendAudit("RECOVERY_BLOCKED", ["tx_id": tx, "reason": reason])
}

func loadCurrentHash() -> String? {
    guard safeRegularFile(targetPath), let d = readData(targetPath) else { return nil }
    return sha256(d)
}

// Startup recovery: do not auto-resume any unfinished transaction. Mark it
// blocked and require Human/admin action. A consumed grant never reruns.
func recoverOnStartup() {
    let files = (try? fm.contentsOfDirectory(atPath: journalDir)) ?? []
    for f in files where f.hasSuffix(".json") {
        let p = journalDir + "/" + f
        guard var j = readJSON(p), let st = j["state"] as? String else { continue }
        if st == "VERIFIED" || st == "ABORTED" { continue }
        let tx = j["tx_id"] as? String ?? f
        j["state"] = "RECOVERY_BLOCKED"
        j["blocked_at"] = now()
        writeJSON(j, to: p)
        setBlocked(tx, "UNFINISHED_TX")
        stderrLog("recovery: blocked unfinished \(tx) state=\(st)")
    }
}

// Increment generation epoch on every broker start. Grants bind to epoch, so
// unexecuted old grants become stale after a restart. This is an application
// check only; it does not fence a same-UID stale Broker/child/old FD.
var epoch = 1
func bumpEpoch() {
    if let e = readJSON(stateDir + "/epoch.json")?["epoch"] as? Int { epoch = e + 1 }
    writeJSON(["epoch": epoch], to: stateDir + "/epoch.json")
    appendAudit("BROKER_START", ["epoch": epoch, "uid": Int(getuid())])
}

// MARK: - transaction

func journalSave(_ j: [String: Any]) {
    writeJSON(j, to: journalDir + "/\(j["tx_id"] as! String).json")
}
func setJournal(_ tx: String, _ j: inout [String: Any], _ state: String) {
    j["state"] = state; j["updated_at"] = now(); journalSave(j)
    appendAudit("TX_\(state)", ["tx_id": tx])
}
func fault(_ p: String, ifName name: String, enabled: Bool) {
    if enabled && p == name { fputs("[broker] TEST_FAULT \(name)\n", stderr); exit(137) }
}
func parentOf(_ p: String) -> String { (p as NSString).deletingLastPathComponent }

func executeTransaction(request: [String: Any], content: Data, grantID: String, faultPoint: String?, peer: NSXPCConnection) -> [String: Any] {
    if !allowedTarget(targetPath) { return ["ok": false, "error": "TARGET_PATH_REVALIDATION_FAILED"] }
    if let b = blockState { return ["ok": false, "error": "RECOVERY_BLOCKED", "blocked": b] }
    let op = request["operation"] as! String
    let expectedPre = request["expected_pre_hash"] as! String
    let expectedPost = request["expected_post_hash"] as! String
    let tx = UUID().uuidString.lowercased()
    let tmpPath = tempDir + "/\(tx).tmp"
    let backupPath = backupDir + "/\(tx).bak"
    let evidencePath = evidenceDir + "/\(tx).json"

    // Check current state / preconditions.
    let cur = readData(targetPath)
    let curHash = cur.map { sha256($0) }
    if op == "UPDATE" {
        guard let ch = curHash, ch == expectedPre else { return ["ok": false, "error": "PRE_HASH_MISMATCH"] }
    } else if op == "CREATE" {
        if cur != nil { return ["ok": false, "error": "TARGET_EXISTS"] }
    }
    if sha256(content) != expectedPost { return ["ok": false, "error": "POST_HASH_MISMATCH"] }

    var j: [String: Any] = ["tx_id": tx, "grant_id": grantID, "operation": op, "target": targetPath, "expected_pre_hash": expectedPre, "expected_post_hash": expectedPost, "started_at": now(), "state": "STARTING"]
    journalSave(j); appendAudit("TX_START", ["tx_id": tx, "grant_id": grantID])
    setJournal(tx, &j, "INTENT_PERSISTED")

    if op == "UPDATE" {
        // Backup via new fd, fsync, reread hash.
        let bfd = open(backupPath, O_WRONLY | O_CREAT | O_EXCL, 0o600)
        if bfd < 0 { return ["ok": false, "error": "BACKUP_OPEN_FAILED", "tx": tx] }
        writeAll(bfd, cur!); _ = fsync(bfd); close(bfd)
        guard let bd = readData(backupPath), sha256(bd) == expectedPre else { return ["ok": false, "error": "BACKUP_HASH_MISMATCH", "tx": tx] }
        j["backup"] = backupPath
        setJournal(tx, &j, "BACKUP_VERIFIED")
    }

    // Stage content into a new temp file; keep the same fd for the final reread.
    let tfd = open(tmpPath, O_RDWR | O_CREAT | O_EXCL, 0o600)
    if tfd < 0 { return ["ok": false, "error": "TEMP_OPEN_FAILED", "tx": tx] }
    writeAll(tfd, content); _ = fsync(tfd)
    let fh = FileHandle(fileDescriptor: tfd, closeOnDealloc: false)
    try? fh.seek(toOffset: 0)
    guard let sameFdData = try? fh.readToEnd(), sha256(sameFdData) == expectedPost else {
        close(tfd); return ["ok": false, "error": "SAME_FD_HASH_MISMATCH", "tx": tx]
    }
    close(tfd)
    j["temp"] = tmpPath
    setJournal(tx, &j, "STAGED_SAME_FD_VERIFIED")
    // Re-check target immediately before final write (still same broker lock).
    let cur2 = readData(targetPath); let cur2h = cur2.map { sha256($0) }
    if op == "UPDATE" { if cur2h != expectedPre { return ["ok": false, "error": "PRE_HASH_CHANGED", "tx": tx] } }
    else if cur2 != nil { return ["ok": false, "error": "TARGET_APPEARED", "tx": tx] }

    if !allowedTarget(targetPath) { return ["ok": false, "error": "TARGET_PATH_REVALIDATION_FAILED", "tx": tx] }
    setJournal(tx, &j, "FINAL_REPLACE_INTENT")
    fault(faultPoint ?? "", ifName: "before_replace", enabled: testFaults)
    if op == "CREATE" {
        if link(tmpPath, targetPath) != 0 { return ["ok": false, "error": "CREATE_NO_REPLACE_FAILED", "tx": tx] }
        unlink(tmpPath)
    } else {
        if rename(tmpPath, targetPath) != 0 { return ["ok": false, "error": "RENAME_FAILED", "tx": tx] }
    }
    fsyncDir(parentOf(targetPath))
    fault(faultPoint ?? "", ifName: "after_replace", enabled: testFaults)

    // Final read from the target path after parent fsync.
    guard let finalData = readData(targetPath), sha256(finalData) == expectedPost else { return ["ok": false, "error": "FINAL_HASH_MISMATCH", "tx": tx] }
    setJournal(tx, &j, "FINAL_HASH_VERIFIED")
    let ev: [String: Any] = ["tx_id": tx, "grant_id": grantID, "operation": op, "target": targetPath, "expected_pre_hash": expectedPre, "expected_post_hash": expectedPost, "final_hash": sha256(finalData), "backup": j["backup"] ?? "", "completed_at": now()]
    writeJSON(ev, to: evidencePath); appendAudit("TX_EVIDENCE", ["tx_id": tx])
    j["evidence"] = evidencePath
    setJournal(tx, &j, "VERIFIED")
    return ["ok": true, "tx_id": tx, "final_hash": sha256(finalData), "evidence": evidencePath]
}

// MARK: - XPC endpoint

final class Service: NSObject, B9XPC {
    var peer: NSXPCConnection?
    init(_ c: NSXPCConnection) { self.peer = c }
    func call(_ request: Data, withReply reply: @escaping (Data) -> Void) {
        let out = serial.sync { handle(request, peer: peer!) }
        reply(jsonData(out))
    }
}

func handle(_ data: Data, peer: NSXPCConnection) -> [String: Any] {
    guard let o = try? JSONSerialization.jsonObject(with: data) as? [String: Any], let action = o["action"] as? String else { return ["ok": false, "error": "BAD_JSON"] }
    let euid = peer.effectiveUserIdentifier
    switch action {
    case "status":
        var s: [String: Any] = ["ok": true, "epoch": epoch, "broker_uid": Int(getuid()), "peer_uid": Int(euid), "peer_pid": Int(peer.processIdentifier), "peer_asid": Int(peer.auditSessionIdentifier), "target_hash": loadCurrentHash() ?? "ABSENT", "audit_head": auditHead, "audit_seq": auditSeq, "blocked": blockState ?? NSNull()]
        let j = (try? fm.contentsOfDirectory(atPath: journalDir)) ?? []
        s["journals"] = j.filter { $0.hasSuffix(".json") }
        return s
    case "authorize":
        guard euid == adminUID else { return ["ok": false, "error": "UNAUTHORIZED_ACTION_UID"] }
        guard let r = o["request"] as? [String: Any], let contentB64 = o["content_b64"] as? String, let content = Data(base64Encoded: contentB64) else { return ["ok": false, "error": "BAD_AUTHORIZE_PAYLOAD"] }
        if let e = validateRequest(r) { return ["ok": false, "error": e] }
        guard sha256(content) == (r["expected_post_hash"] as! String) else { return ["ok": false, "error": "AUTHORIZE_CONTENT_HASH_MISMATCH"] }
        guard (r["authorization_state"] as! String) == "ACTIVE" else { return ["ok": false, "error": "BAD_AUTH_STATE"] }
        let gid = UUID().uuidString.lowercased(); let token = randomHex(32)
        let g: [String: Any] = ["grant_id": gid, "token_hash": sha256(Data(token.utf8)), "request_canonical": String(data: canonical(r), encoding: .utf8)!, "state": "ACTIVE", "epoch": epoch, "created_at": now(), "tx_id": NSNull()]
        writeJSON(g, to: grantPath(gid))
        appendAudit("GRANT_ISSUED", ["grant_id": gid, "change_id": r["change_id"]!, "peer_uid": Int(euid), "peer_pid": Int(peer.processIdentifier), "peer_asid": Int(peer.auditSessionIdentifier), "tx_id": NSNull()])
        return ["ok": true, "grant_id": gid, "token": token, "epoch": epoch]
    case "revoke":
        guard euid == adminUID else { return ["ok": false, "error": "UNAUTHORIZED_ACTION_UID"] }
        guard let gid = o["grant_id"] as? String, var g = loadGrant(gid) else { return ["ok": false, "error": "GRANT_NOT_FOUND"] }
        if (g["state"] as? String) == "ACTIVE" { g["state"] = "REVOKED"; writeJSON(g, to: grantPath(gid)); appendAudit("GRANT_REVOKED", ["grant_id": gid]) }
        return ["ok": true, "state": g["state"] ?? "?"]
    case "execute":
        guard euid == clientUID else { return ["ok": false, "error": "UNAUTHORIZED_ACTION_UID"] }
        guard let gid = o["grant_id"] as? String, let token = o["token"] as? String, let r = o["request"] as? [String: Any], let contentB64 = o["content_b64"] as? String, let content = Data(base64Encoded: contentB64) else { return ["ok": false, "error": "BAD_EXECUTE_PAYLOAD"] }
        guard var g = loadGrant(gid), let tokenHash = g["token_hash"] as? String else { return ["ok": false, "error": "GRANT_NOT_FOUND"] }
        guard sha256(Data(token.utf8)) == tokenHash else { return ["ok": false, "error": "BAD_GRANT_TOKEN"] }
        guard let storedCanon = g["request_canonical"] as? String, storedCanon == String(data: canonical(r), encoding: .utf8)! else { return ["ok": false, "error": "AUTHORIZATION_MISMATCH"] }
        guard (g["epoch"] as? Int) == epoch else { return ["ok": false, "error": "STALE_EPOCH"] }
        guard let expS = r["expiration"] as? String, let exp = Int(expS), exp > now() else { return ["ok": false, "error": "EXPIRED"] }
        let state = g["state"] as? String ?? "?"
        if state == "REVOKED" { return ["ok": false, "error": "REVOKED"] }
        if state == "CONSUMED" {
            if let res = g["result"] as? [String: Any], let oldCanon = g["request_canonical"] as? String, oldCanon == String(data: canonical(r), encoding: .utf8)! { var rr = res; rr["idempotent"] = true; return rr }
            return ["ok": false, "error": "ALREADY_CONSUMED"]
        }
        guard state == "ACTIVE" else { return ["ok": false, "error": "NOT_ACTIVE"] }
        guard let lock = acquireLock() else { return ["ok": false, "error": "BUSY"] }
        defer { releaseLock(lock) }
        // Reload after acquiring the lock, in case of a race.
        guard var g2 = loadGrant(gid), (g2["state"] as? String) == "ACTIVE", (g2["token_hash"] as? String) == tokenHash else { return ["ok": false, "error": "ALREADY_CONSUMED_OR_BUSY"] }
        let fp = o["__fault"] as? String
        g2["state"] = "CONSUMED"; g2["consumed_at"] = now()
        writeJSON(g2, to: grantPath(gid)); appendAudit("GRANT_CONSUMED", ["grant_id": gid])
        if testFaults && fp == "after_consume" { exit(137) }
        let result = executeTransaction(request: r, content: content, grantID: gid, faultPoint: fp, peer: peer)
        if (result["ok"] as? Bool) == true {
            g2["result"] = result; currentResult = result
            writeJSON(g2, to: grantPath(gid))
        }
        return result
    default: return ["ok": false, "error": "UNKNOWN_ACTION"]
    }
}
var currentResult: [String: Any]? = nil

final class ListenerDelegate: NSObject, NSXPCListenerDelegate {
    func listener(_ listener: NSXPCListener, shouldAcceptNewConnection c: NSXPCConnection) -> Bool {
        let svc = Service(c)
        c.exportedInterface = NSXPCInterface(with: B9XPC.self)
        c.exportedObject = svc
        if let req = ProcessInfo.processInfo.environment["B9_SIGNING_REQUIREMENT"], !req.isEmpty {
            c.setCodeSigningRequirement(req)
        }
        c.resume()
        return true
    }
}

// MARK: - main

for d in [storeRoot, grantDir, journalDir, tempDir, backupDir, evidenceDir, stateDir, auditDir] { makeDirs([d]) }
loadAuditHead()
recoverOnStartup()
bumpEpoch()
let listener = NSXPCListener(machServiceName: serviceName)
let delegate = ListenerDelegate()
listener.delegate = delegate
listener.resume()
stderrLog("listening \(serviceName) uid=\(getuid()) root=\(storeRoot) epoch=\(epoch)")
RunLoop.main.run()
