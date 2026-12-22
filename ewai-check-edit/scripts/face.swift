import Vision
import AppKit
for p in CommandLine.arguments.dropFirst() {
  guard let i=NSImage(contentsOfFile:p), let c=i.cgImage(forProposedRect:nil,context:nil,hints:nil) else {print(p,"noimg");continue}
  let r=VNDetectFaceRectanglesRequest(); try? VNImageRequestHandler(cgImage:c).perform([r])
  let f=(r.results ?? []).max{$0.boundingBox.width<$1.boundingBox.width}
  let n=(p as NSString).lastPathComponent
  if let b=f?.boundingBox {print(n,String(format:"%.1f",b.midX*100))} else {print(n,"none")}
}
