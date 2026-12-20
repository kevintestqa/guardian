// Decode an iOS app-switcher snapshot (.ktx, or any image ImageIO reads) to PNG and print the text in it.
// Usage: swift scripts/tools/snapshot-text.swift <snapshot.ktx> <out.png>
// Prints a JSON array of recognized lines (Vision, accurate level, on-device). Used by scripts/impa-capture.py.
import Foundation
import ImageIO
import UniformTypeIdentifiers
import Vision

let (src, dst) = (URL(fileURLWithPath: CommandLine.arguments[1]), URL(fileURLWithPath: CommandLine.arguments[2]))
guard let source = CGImageSourceCreateWithURL(src as CFURL, nil),
      let image = CGImageSourceCreateImageAtIndex(source, 0, nil) else {
    FileHandle.standardError.write("can't decode \(src.path)\n".data(using: .utf8)!)
    exit(1)
}
let out = CGImageDestinationCreateWithURL(dst as CFURL, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(out, image, nil)
CGImageDestinationFinalize(out)

let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.usesLanguageCorrection = false // keep "$3,112.05" exactly as drawn
try VNImageRequestHandler(cgImage: image).perform([request])
let lines = (request.results ?? []).compactMap { $0.topCandidates(1).first?.string }
print(String(data: try JSONSerialization.data(withJSONObject: lines), encoding: .utf8)!)
