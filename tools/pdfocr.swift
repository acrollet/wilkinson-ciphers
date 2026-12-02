import Foundation
import Vision
import PDFKit
import AppKit

// usage: pdfocr <pdf> <firstIndex> <lastIndex> [pngdir]
// prints TSV: pageIndex(0-based) \t W \t H \t x0 \t y0 \t x1 \t y1 \t text  (pixels, origin top-left)
let args = CommandLine.arguments
guard args.count >= 4, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else {
    FileHandle.standardError.write("usage/pdf error; \n".data(using: .utf8)!); exit(1)
}
let first = Int(args[2])!, last = min(Int(args[3])!, doc.pageCount - 1)
let pngdir: String? = args.count > 4 ? args[4] : nil
FileHandle.standardError.write("pages \(doc.pageCount)\n".data(using: .utf8)!)
for i in first...last {
    autoreleasepool {
        guard let page = doc.page(at: i) else { return }
        let box = page.bounds(for: .mediaBox)
        let target: CGFloat = 2400.0
        let scale = target / max(box.width, box.height)
        let W = Int(box.width * scale), H = Int(box.height * scale)
        let cs = CGColorSpaceCreateDeviceRGB()
        guard let ctx = CGContext(data: nil, width: W, height: H, bitsPerComponent: 8, bytesPerRow: 0, space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { return }
        ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
        ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))
        ctx.scaleBy(x: scale, y: scale)
        ctx.translateBy(x: -box.origin.x, y: -box.origin.y)
        page.draw(with: .mediaBox, to: ctx)
        guard let cg = ctx.makeImage() else { return }
        if let d = pngdir {
            let rep = NSBitmapImageRep(cgImage: cg)
            if let data = rep.representation(using: .jpeg, properties: [.compressionFactor: 0.7]) {
                try? data.write(to: URL(fileURLWithPath: "\(d)/idx\(String(format: "%04d", i)).jpg"))
            }
        }
        let req = VNRecognizeTextRequest()
        req.recognitionLevel = .accurate
        req.usesLanguageCorrection = false
        req.recognitionLanguages = ["en-US"]
        let handler = VNImageRequestHandler(cgImage: cg, options: [:])
        do { try handler.perform([req]) } catch { return }
        for obs in (req.results ?? []) {
            guard let cand = obs.topCandidates(1).first else { continue }
            let b = obs.boundingBox
            let x0 = Int(b.minX * CGFloat(W)), x1 = Int(b.maxX * CGFloat(W))
            let y0 = Int((1 - b.maxY) * CGFloat(H)), y1 = Int((1 - b.minY) * CGFloat(H))
            print("\(i)\t\(W)\t\(H)\t\(x0)\t\(y0)\t\(x1)\t\(y1)\t\(cand.string)")
        }
    }
}
