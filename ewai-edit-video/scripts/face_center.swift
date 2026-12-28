// Where the largest face sits in each image: swift face_center.swift <frame.jpg> [...]
// Prints the face centre in pixels, x from the left and y from the top.
import Vision
import AppKit
for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print("\(path): can't read"); continue }
    let req = VNDetectFaceRectanglesRequest()
    try? VNImageRequestHandler(cgImage: cg).perform([req])
    let faces = (req.results ?? []).sorted { $0.boundingBox.width > $1.boundingBox.width }
    guard let b = faces.first?.boundingBox else { print("\(path): no face"); continue }
    let w = Double(cg.width), h = Double(cg.height)
    print(String(format: "%@: x %.0f  y %.0f  face width %.0f  (image %.0fx%.0f)", (path as NSString).lastPathComponent, b.midX * w, (1 - b.midY) * h, b.width * w, w, h))
}
