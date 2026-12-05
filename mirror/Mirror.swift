import Foundation

/// The D6 oracle: each app vs the spec (SPEC_VIOLATION), and the apps vs each other (PARITY_DIFF).
struct Finding: Codable, Equatable {
    enum Kind: String, Codable { case SPEC_VIOLATION, PARITY_DIFF }
    let kind: Kind
    let checkpoint: String
    let id: String
    let app: String?      // which app broke the spec (nil for parity diffs)
    let expected: String? // from checkpoints.json (nil for parity diffs)
    let hyrule: String?
    let lorule: String?
}

struct CheckpointResult: Codable {
    let name: String
    let hyrule: Snapshot
    let lorule: Snapshot
    let findings: [Finding]
}

enum Mirror {
    static let absent = "<absent>"

    static func compare(_ cp: MirrorContract.Checkpoint, hyrule: Snapshot, lorule: Snapshot,
                        allowedParityDiffs: Set<String>) -> [Finding] {
        var findings: [Finding] = []

        // Spec check: each app on its own against the expected values.
        for (app, snap) in [("hyrule", hyrule), ("lorule", lorule)] {
            for (id, expected) in cp.expect.sorted(by: { $0.key < $1.key }) where snap[id] != expected {
                findings.append(Finding(kind: .SPEC_VIOLATION, checkpoint: cp.name, id: id, app: app,
                                        expected: expected, hyrule: hyrule[id] ?? absent, lorule: lorule[id] ?? absent))
            }
            for id in (cp.absent ?? []).sorted() where snap[id] != nil {
                findings.append(Finding(kind: .SPEC_VIOLATION, checkpoint: cp.name, id: id, app: app,
                                        expected: absent, hyrule: hyrule[id] ?? absent, lorule: lorule[id] ?? absent))
            }
        }

        // Mirror check: everything either app showed, compared directly.
        for id in Set(hyrule.keys).union(lorule.keys).sorted() where !allowedParityDiffs.contains(id) {
            if hyrule[id] != lorule[id] {
                findings.append(Finding(kind: .PARITY_DIFF, checkpoint: cp.name, id: id, app: nil,
                                        expected: nil, hyrule: hyrule[id] ?? absent, lorule: lorule[id] ?? absent))
            }
        }
        return findings
    }
}
