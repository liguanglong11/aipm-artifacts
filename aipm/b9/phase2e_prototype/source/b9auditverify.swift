// EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION
// Verifies SHA-256 self-hash, prev-link continuity, contiguous sequence, and
// optionally compares the final head with a head snapshot supplied by caller.
import Foundation
import CryptoKit
func hex(_ d: Data) -> String { d.map { String(format: "%02x", $0) }.joined() }
guard CommandLine.arguments.count == 2 || CommandLine.arguments.count == 3, let s = try? String(contentsOfFile: CommandLine.arguments[1], encoding: .utf8) else { fputs("usage: b9auditverify <audit.jsonl> [head.json]\n", stderr); exit(2) }
var expectedSeq = 1
var previousHash = "GENESIS"
var errors = 0
var records = 0
for rawLine in s.split(whereSeparator: { $0 == "\n" || $0 == "\r" }) {
    let line = String(rawLine)
    guard let d = line.data(using: .utf8), var rec = try? JSONSerialization.jsonObject(with: d) as? [String: Any], let hash = rec.removeValue(forKey: "hash") as? String, let prev = rec["prev"] as? String else { fputs("bad record\n", stderr); exit(2) }
    guard let seqNum = (rec["seq"] as? NSNumber)?.intValue else { fputs("missing seq\n", stderr); exit(2) }
    if seqNum != expectedSeq { errors += 1; print("SEQ_MISMATCH at seq=\(seqNum) expected=\(expectedSeq)") }
    if prev != previousHash { errors += 1; print("LINK_MISMATCH seq=\(seqNum)") }
    let body = try! JSONSerialization.data(withJSONObject: rec, options: [.sortedKeys])
    let calc = hex(Data(SHA256.hash(data: Data(prev.utf8) + body)))
    if calc != hash { errors += 1; print("HASH_MISMATCH seq=\(seqNum)") }
    previousHash = hash
    records += 1
    expectedSeq = seqNum + 1
}
if CommandLine.arguments.count == 3 {
    guard let hd = try? Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[2])), let h = try? JSONSerialization.jsonObject(with: hd) as? [String: Any] else { fputs("bad head file\n", stderr); exit(2) }
    let hs = (h["seq"] as? NSNumber)?.intValue ?? -1
    let hh = h["hash"] as? String ?? ""
    if hs != records { errors += 1; print("HEAD_SEQ_MISMATCH head=\(hs) records=\(records)") }
    if hh != previousHash { errors += 1; print("HEAD_HASH_MISMATCH") }
}
print("records=\(records) final_hash=\(previousHash) errors=\(errors)")
exit(errors == 0 ? 0 : 1)
