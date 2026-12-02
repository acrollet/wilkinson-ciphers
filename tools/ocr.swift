import Foundation
import Vision
import AppKit

// usage: ocr <image> ... ; prints TSV: file \t x0 \t y0 \t x1 \t y1 \t text   (pixel coords, origin top-left)
for path in CommandLine.arguments.dropFirst() {
    guard let img = NSImage(contentsOfFile: path),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        FileHandle.standardError.write("cannot load \(path)\n".data(using: .utf8)!)
        continue
    }
    let W = Double(cg.width), H = Double(cg.height)
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    req.recognitionLanguages = ["en-US"]
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    do { try handler.perform([req]) } catch { continue }
    for obs in (req.results ?? []) {
        guard let cand = obs.topCandidates(1).first else { continue }
        let b = obs.boundingBox
        let x0 = b.minX * W, x1 = b.maxX * W
        let y0 = (1 - b.maxY) * H, y1 = (1 - b.minY) * H
        print("\((path as NSString).lastPathComponent)\t\(Int(x0))\t\(Int(y0))\t\(Int(x1))\t\(Int(y1))\t\(cand.string)")
    }
}
