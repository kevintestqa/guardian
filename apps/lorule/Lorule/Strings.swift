import Foundation

/// User-facing strings (Nabooru, LRL-12), from Localizable.xcstrings. Each app keeps its own string files;
/// scripts/strings-check.py checks that Lorule's and Hyrule's agree key by key.
func L(_ key: String, _ args: CVarArg...) -> String {
    let format = Bundle.main.localizedString(forKey: key, value: nil, table: nil)
    return args.isEmpty ? format : String(format: format, arguments: args)
}
