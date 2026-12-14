import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

// The same emblem as the web header, with the transparent inset used by Finder.
let size = 1024
let inset: CGFloat = 88
let output = URL(fileURLWithPath: CommandLine.arguments[1])
let context = CGContext(
    data: nil, width: size, height: size, bitsPerComponent: 8, bytesPerRow: size * 4,
    space: CGColorSpace(name: CGColorSpace.sRGB)!,
    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
)!
let scale = (CGFloat(size) - 2 * inset) / 42
context.translateBy(x: inset, y: CGFloat(size) - inset)
context.scaleBy(x: scale, y: -scale)
context.setFillColor(red: 32 / 255, green: 61 / 255, blue: 53 / 255, alpha: 1)
context.addPath(CGPath(roundedRect: CGRect(x: 0, y: 0, width: 42, height: 42),
                       cornerWidth: 8, cornerHeight: 8, transform: nil))
context.fillPath()
context.setStrokeColor(red: 235 / 255, green: 237 / 255, blue: 181 / 255, alpha: 1)
context.setLineWidth(2.8)
context.setLineCap(.round)
context.setLineJoin(.round)
context.move(to: CGPoint(x: 7, y: 27))
for (x, y) in [(14, 27), (20, 12), (24, 31), (29, 18), (32, 24), (36, 24)] {
    context.addLine(to: CGPoint(x: x, y: y))
}
context.strokePath()
let file = CGImageDestinationCreateWithURL(output as CFURL, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(file, context.makeImage()!, nil)
guard CGImageDestinationFinalize(file) else {
    fatalError("Could not save logo")
}
