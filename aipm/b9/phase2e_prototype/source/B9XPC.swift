// EXPERIMENTAL / DISPOSABLE / NOT FOR PRODUCTION
// Phase 2E isolated B+ Split Store prototype — not a production broker.

import Foundation

@objc public protocol B9XPC {
    func call(_ request: Data, withReply reply: @escaping (Data) -> Void)
}
