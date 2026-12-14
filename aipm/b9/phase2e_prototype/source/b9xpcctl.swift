// EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION
// Generic test client. The copy's code-signing identifier and the caller UID
// determine which broker operations the daemon permits.

import Foundation

if CommandLine.arguments.count != 2 {
    fputs("usage: b9xpcctl <request-json-file>\n", stderr); exit(2)
}
let path = CommandLine.arguments[1]
let req: Data?
if path == "-" { req = FileHandle.standardInput.readDataToEndOfFile() }
else { req = try? Data(contentsOf: URL(fileURLWithPath: path)) }
guard let req = req else {
    fputs("cannot read request file\n", stderr); exit(1)
}
let conn = NSXPCConnection(machServiceName: "com.aipm.b9.testbroker", options: [])
conn.remoteObjectInterface = NSXPCInterface(with: B9XPC.self)
conn.invalidationHandler = { fputs("xpc_invalidated\n", stderr) }
conn.interruptionHandler = { fputs("xpc_interrupted\n", stderr) }
conn.resume()
let sem = DispatchSemaphore(value: 0)
var done = false
let proxy = conn.remoteObjectProxyWithErrorHandler { err in
    fputs("xpc_error=\(err)\n", stderr); sem.signal()
} as? B9XPC
if proxy == nil { fputs("no proxy\n", stderr); exit(1) }
proxy!.call(req) { reply in
    if let s = String(data: reply, encoding: .utf8) { print(s) } else { fputs("bad reply\n", stderr) }
    done = true
    sem.signal()
}
_ = sem.wait(timeout: .now() + 60)
conn.invalidate()
if !done { exit(1) }
