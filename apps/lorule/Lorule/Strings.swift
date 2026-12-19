import Foundation

/// The English table, for keys a language is missing: iOS doesn't fall back per key and would show the key itself.
private let english = Bundle.main.path(forResource: "en", ofType: "lproj").flatMap(Bundle.init(path:))

/// User-facing strings (Nabooru, LRL-12), from Localizable.xcstrings. Each app keeps its own string files;
/// scripts/strings-check.py checks that Lorule's and Hyrule's agree key by key.
func L(_ key: String, _ args: CVarArg...) -> String {
    var format = Bundle.main.localizedString(forKey: key, value: nil, table: nil)
    if format == key, let english { format = english.localizedString(forKey: key, value: nil, table: nil) }
    return args.isEmpty ? format : String(format: format, arguments: args)
}
