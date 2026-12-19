// Ink extent of the first block of dark text below the status bar (the filled email field).
import Foundation
import CoreGraphics
import ImageIO
for path in CommandLine.arguments.dropFirst() {
    let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: path) as CFURL, nil)!
    let img = CGImageSourceCreateImageAtIndex(src, 0, nil)!
    let w = img.width, h = img.height
    var buf = [UInt8](repeating: 0, count: w * h * 4)
    let ctx = CGContext(data: &buf, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
                        space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
    func dark(_ x: Int, _ y: Int) -> Bool { let i = (y * w + x) * 4; return buf[i] < 80 && buf[i+1] < 80 && buf[i+2] < 80 }
    var block: [Int] = []
    for y in 140..<(h / 2) {
        let n = (80..<(w - 80)).filter { dark($0, y) }.count
        if n > 3 { if let last = block.last, y - last > 3 { break }; block.append(y) }
    }
    var minX = w, maxX = 0
    for y in block { for x in 80..<(w - 80) where dark(x, y) { minX = min(minX, x); maxX = max(maxX, x) } }
    print("\(path.split(separator: "/").suffix(3).joined(separator: "/")): x \(minX)..\(maxX) width \(maxX - minX) px, ink height \(block.last! - block.first!) px")
}
