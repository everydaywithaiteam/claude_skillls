// Cut the person out of a photo with Apple Vision, on this Mac. Full-frame output, so callers
// can tell where the photo itself cropped an arm. Usage: cutout <photo> <out.png>
import CoreImage
import Foundation
import Vision

func fail(_ m: String) -> Never { FileHandle.standardError.write((m + "\n").data(using: .utf8)!); exit(1) }
let a = CommandLine.arguments
guard a.count == 3 else { fail("usage: cutout <photo> <out.png>") }
guard let img = CIImage(contentsOf: URL(fileURLWithPath: a[1]), options: [.applyOrientationProperty: true])
else { fail("cannot read \(a[1])") }
let handler = VNImageRequestHandler(ciImage: img)
let request = VNGenerateForegroundInstanceMaskRequest()
do {
    try handler.perform([request])
    guard let o = request.results?.first else { fail("no person found in \(a[1])") }
    let b = try o.generateMaskedImage(ofInstances: o.allInstances, from: handler, croppedToInstancesExtent: false)
    try CIContext().writePNGRepresentation(
        of: CIImage(cvPixelBuffer: b), to: URL(fileURLWithPath: a[2]), format: .RGBA8,
        colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!)
} catch { fail("cutout failed: \(error)") }
