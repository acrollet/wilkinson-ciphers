import Foundation
import Vision
import PDFKit
import AppKit

// usage: linemodel <pdf> <firstIdx> <lastIdx> [--noocr]
// Segments each page into two columns and physical text lines by ink projection, classifies indented
// continuation lines, numbers entries, and OCRs each line.
// TSV out: idx  col  line  entry  cont(0/1)  y0  y1  xleft  indentPx  text
let args = CommandLine.arguments
guard args.count >= 4, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else { exit(1) }
let first = Int(args[2])!, last = min(Int(args[3])!, doc.pageCount - 1)
let doOCR = !args.contains("--noocr")
let H = 2400

func render(_ page: PDFPage) -> (CGImage, [UInt8], Int, Int)? {
    let box = page.bounds(for: .mediaBox)
    let scale = CGFloat(H) / box.height
    let W = Int(box.width * scale)
    var buf = [UInt8](repeating: 255, count: W * H)
    let cs = CGColorSpaceCreateDeviceGray()
    let img: CGImage? = buf.withUnsafeMutableBytes { ptr -> CGImage? in
        guard let ctx = CGContext(data: ptr.baseAddress, width: W, height: H, bitsPerComponent: 8, bytesPerRow: W, space: cs, bitmapInfo: CGImageAlphaInfo.none.rawValue) else { return nil }
        ctx.setFillColor(gray: 1, alpha: 1); ctx.fill(CGRect(x: 0, y: 0, width: W, height: H))
        ctx.interpolationQuality = .high
        ctx.scaleBy(x: scale, y: scale); ctx.translateBy(x: -box.origin.x, y: -box.origin.y)
        page.draw(with: .mediaBox, to: ctx)
        return ctx.makeImage()
    }
    guard let cg = img else { return nil }
    return (cg, buf, W, H)   // buf row 0 = top of page (CG bitmap memory is top-down)
}

func median(_ a: [Int]) -> Int { let s = a.sorted(); return s.isEmpty ? 0 : s[s.count / 2] }

func ocrLine(_ cg: CGImage, _ x0: Int, _ y0: Int, _ x1: Int, _ y1: Int) -> String {
    let pad = 6
    let rx = max(0, x0 - pad), ry = max(0, y0 - pad)
    let rw = min(cg.width - rx, x1 - x0 + 2 * pad), rh = min(cg.height - ry, y1 - y0 + 2 * pad)
    guard rw > 10, rh > 6, let crop = cg.cropping(to: CGRect(x: rx, y: ry, width: rw, height: rh)) else { return "" }
    // paste onto white canvas, 2x upscaled with margin
    let s = 2, m = 30
    let cw = rw * s + 2 * m, ch = rh * s + 2 * m
    guard let ctx = CGContext(data: nil, width: cw, height: ch, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue) else { return "" }
    ctx.setFillColor(gray: 1, alpha: 1); ctx.fill(CGRect(x: 0, y: 0, width: cw, height: ch))
    ctx.interpolationQuality = .high
    ctx.draw(crop, in: CGRect(x: m, y: m, width: rw * s, height: rh * s))
    guard let big = ctx.makeImage() else { return "" }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    req.recognitionLanguages = ["en-US"]
    try? VNImageRequestHandler(cgImage: big, options: [:]).perform([req])
    let obs = (req.results ?? []).sorted { $0.boundingBox.minX < $1.boundingBox.minX }
    return obs.compactMap { $0.topCandidates(1).first?.string }.joined(separator: " ")
}

for idx in first...last {
    autoreleasepool {
        guard let page = doc.page(at: idx) else { FileHandle.standardError.write("nopage\n".data(using: .utf8)!); return }
        guard let (cg, px, W, _) = render(page) else { FileHandle.standardError.write("norender\n".data(using: .utf8)!); return }
        if CommandLine.arguments.contains("--debug") { FileHandle.standardError.write("W \(W) dark \(px.filter{$0<140}.count)\n".data(using: .utf8)!) }
        func ink(_ x: Int, _ y: Int) -> Bool { return px[y * W + x] < 140 }
        // --- vertical extent of the text block: rows with ink, ignore page-edge junk
        // --- gutter: within central 30% of width, the x with the most ink (printed rule) else least ink
        let ya = Int(Double(H) * 0.10), yb = Int(Double(H) * 0.80)
        var best = -1, bestCount = -1
        var colInk = [Int](repeating: 0, count: W)
        for x in 0..<W { var c = 0; for y in ya..<yb where ink(x, y) { c += 1 }; colInk[x] = c }
        for x in Int(Double(W) * 0.35)..<Int(Double(W) * 0.65) {
            let c = colInk[x] + (x > 0 ? colInk[x - 1] : 0) + (x + 1 < W ? colInk[x + 1] : 0)
            if c > bestCount { bestCount = c; best = x }
        }
        var gutter = best
        if bestCount < Int(Double(yb - ya) * 0.9) {   // no clear rule: use emptiest band
            var minC = Int.max
            for x in Int(Double(W) * 0.40)..<Int(Double(W) * 0.60) {
                var c = 0; for dx in -6...6 { c += colInk[min(W - 1, max(0, x + dx))] }
                if c < minC { minC = c; gutter = x }
            }
        }
        // column x-ranges: from gutter outward until page margin (long empty region) -- just use page bounds with a margin
        let gm = 8
        let colRanges = [(4, gutter - gm), (gutter + gm, W - 4)]
        var colTop: [Int: Double] = [:]
        var colData: [Int: ([Int], [(Int, Int)], [Int], [Int], [Int], Int, Int, Int)] = [:]
        for (ci, (cx0, cx1)) in colRanges.enumerated() {
            if cx1 - cx0 < W / 5 { continue }
            let cw = cx1 - cx0
            var prof = [Int](repeating: 0, count: H)
            for y in 0..<H { var c = 0; for x in cx0..<cx1 where ink(x, y) { c += 1 }; prof[y] = c }
            let sortedProf = prof[(H / 10)..<(H * 8 / 10)].sorted()
            let p80 = sortedProf[sortedProf.count * 8 / 10]
            let thr = max(3, Int(0.22 * Double(p80)))
            // runs
            var runs: [(Int, Int)] = []
            var y = 0
            while y < H {
                if prof[y] > thr {
                    var e = y
                    while e + 1 < H && prof[e + 1] > thr { e += 1 }
                    runs.append((y, e)); y = e + 1
                } else { y += 1 }
            }
            // merge runs separated by <= 2 px
            var merged: [(Int, Int)] = []
            for r in runs {
                if let l = merged.last, r.0 - l.1 <= 2 { merged[merged.count - 1] = (l.0, r.1) } else { merged.append(r) }
            }
            // typical line height
            let hs = merged.map { $0.1 - $0.0 + 1 }.filter { $0 >= 14 && $0 <= 90 }
            if CommandLine.arguments.contains("--debug") { FileHandle.standardError.write("col \(ci) range \(cx0)-\(cx1) gutter \(gutter) runs \(runs.count) merged \(merged.count) hs \(hs.count)\n".data(using: .utf8)!) }
            if hs.count < 8 { continue }
            let mh = median(hs)
            // pitch: median distance between consecutive tops of normal-height runs
            let normal = merged.filter { let h = $0.1 - $0.0 + 1; return Double(h) > 0.6 * Double(mh) && Double(h) < 1.5 * Double(mh) }
            var d: [Int] = []
            for k in 1..<normal.count { let g = normal[k].0 - normal[k - 1].0; if Double(g) < 2.2 * Double(mh) { d.append(g) } }
            let pitch = max(mh, median(d))
            // build line bands: drop specks, split tall runs
            var bands: [(Int, Int)] = []
            for r in merged {
                let h = r.1 - r.0 + 1
                if Double(h) < 0.45 * Double(mh) {
                    // small run: attach to neighbour if very close (accent/descender), else drop
                    if let l = bands.last, r.0 - l.1 <= Int(0.25 * Double(mh)) { bands[bands.count - 1] = (l.0, r.1) }
                    continue
                }
                if Double(h) > 1.55 * Double(pitch) {
                    let n = max(2, Int((Double(h) / Double(pitch)).rounded()))
                    if n > 6 { continue }   // big blot / illustration / border
                    for k in 0..<n { bands.append((r.0 + k * h / n, r.0 + (k + 1) * h / n - 1)) }
                } else { bands.append(r) }
            }
            // left ink edge of each band
            var lefts: [Int] = [], rights: [Int] = [], inkw: [Int] = []
            for b in bands {
                let need = max(2, (b.1 - b.0 + 1) / 8)
                var flags = [Bool](repeating: false, count: cx1 - cx0)
                var cols = 0
                for x in cx0..<cx1 {
                    var c = 0; for yy in b.0...b.1 where ink(x, yy) { c += 1 }
                    if c >= need { flags[x - cx0] = true; cols += 1 }
                }
                var lx = cx1, rx = cx0
                let win = 14, req = 7
                var run = 0
                for i in 0..<flags.count {
                    if flags[i] { run += 1 }
                    if i >= win && flags[i - win] { run -= 1 }
                    if run >= req { lx = cx0 + max(0, i - win + 1); while lx < cx1 && !flags[lx - cx0] { lx += 1 }; break }
                }
                run = 0
                for i in stride(from: flags.count - 1, through: 0, by: -1) {
                    if flags[i] { run += 1 }
                    if i + win < flags.count && flags[i + win] { run -= 1 }
                    if run >= req { rx = cx0 + min(flags.count - 1, i + win - 1); while rx > cx0 && !flags[rx - cx0] { rx -= 1 }; break }
                }
                lefts.append(lx); rights.append(rx); inkw.append(cols)
            }
            // discard bands that are mostly empty noise or heavy black bars
            var keep: [Int] = []
            for k in 0..<bands.count {
                let bh = bands[k].1 - bands[k].0 + 1
                let area = Double(inkw[k])
                if area < Double(cw) * 0.04 { continue }
                var tot = 0; for yy in bands[k].0...bands[k].1 { tot += prof[yy] }
                if Double(tot) > 0.55 * Double(bh * cw) { continue }   // solid bar
                keep.append(k)
            }
            if keep.count < 8 { continue }
            // ---- line grid: first body row = topmost dense band; a sparse band exactly one pitch above is a short first line
            func yc(_ k: Int) -> Double { return Double(bands[k].0 + bands[k].1) / 2 }
            var firstDense = -1
            for (j, k) in keep.enumerated() where Double(inkw[k]) > 0.40 * Double(cw) && lefts[k] < cx0 + cw / 2 { firstDense = j; break }
            if firstDense < 0 { continue }
            colTop[ci] = yc(keep[firstDense])
            colData[ci] = (keep, bands, lefts, rights, inkw, pitch, cx0, cx1)
        }
        // shared top across the two columns
        guard let anyTop = colTop.values.min() else { return }
        for ci in 0..<2 {
            guard let (keep, bands, lefts, rights, inkw, pitch, cx0, cx1) = colData[ci] else { continue }
            let cw = cx1 - cx0
            func yc(_ k: Int) -> Double { return Double(bands[k].0 + bands[k].1) / 2 }
            var top = anyTop
            let P = Double(pitch)
            // short first line one pitch above the shared top (in either column)?
            var shortAbove = false
            for cj in 0..<2 {
                guard let (keep2, bands2, lefts2, _, inkw2, _, c0, c1) = colData[cj] else { continue }
                for k in keep2 {
                    let y = Double(bands2[k].0 + bands2[k].1) / 2
                    if abs((anyTop - y) - P) < 0.22 * P && Double(inkw2[k]) > 0.10 * Double(c1 - c0) && lefts2[k] < c0 + (c1 - c0) / 6 { shortAbove = true }
                }
            }
            if shortAbove { top = anyTop - P }
            // body = kept bands at or below top
            let body = keep.filter { yc($0) > top - 0.4 * P }
            if body.count < 5 { continue }
            // refine grid by regression
            var y0 = top, pp = P
            for _ in 0..<3 {
                let ks = body.map { (yc($0) - y0) / pp }.map { $0.rounded() }
                let ysv = body.map { yc($0) }
                let n = Double(body.count), mk = ks.reduce(0, +) / n, my = ysv.reduce(0, +) / n
                var den = 0.0, num = 0.0
                for i in 0..<body.count { den += (ks[i] - mk) * (ks[i] - mk); num += (ks[i] - mk) * (ysv[i] - my) }
                if den > 0 { let b2 = num / den; if abs(b2 - P) < 0.08 * P { pp = b2; y0 = my - b2 * mk } }
            }
            // local left margin: running median of left edges over +-6 neighbouring bands
            let xs = body.map { Double(lefts[$0]) }
            func localMargin(_ j: Int) -> Double {
                let lo = max(0, j - 6), hi = min(body.count - 1, j + 6)
                let w = Array(xs[lo...hi]).sorted()
                return w[w.count / 3]
            }
            var entry = 0
            var lastRow = 0
            for (j, k) in body.enumerated() {
                let row = Int(((yc(k) - y0) / pp).rounded()) + 1
                let indent = xs[j] - localMargin(j)
                let far = indent >= 4.0 * pp || Double(inkw[k]) < 0.03 * Double(cw)
                let cont = !far && indent > 0.42 * pp && entry > 0
                if !cont && !far && row != lastRow { entry += 1 }
                if !far { lastRow = row }
                let text = doOCR ? ocrLine(cg, lefts[k], bands[k].0, rights[k] + 1, bands[k].1 + 1) : ""
                print("\(idx)\t\(ci + 1)\t\(row)\t\(far ? 0 : entry)\t\(cont ? 1 : (far ? 2 : 0))\t\(bands[k].0)\t\(bands[k].1)\t\(lefts[k])\t\(Int(indent))\t\(text)")
            }
        }
    }
}
