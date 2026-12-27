import Foundation
import PDFKit
import AppKit
let args = CommandLine.arguments
let url = URL(fileURLWithPath: args[1])
let outDir = args[2]
guard let doc = PDFDocument(url: url) else { print("cannot open"); exit(1) }
print("pages:", doc.pageCount)
let wanted: [Int] = args.count > 3 ? args.dropFirst(3).compactMap { Int($0) } : Array(1...doc.pageCount)
for p in wanted {
  guard p >= 1, p <= doc.pageCount, let page = doc.page(at: p-1) else { continue }
  let box = page.bounds(for: .mediaBox)
  let scale: CGFloat = 1.3
  let size = NSSize(width: box.width*scale, height: box.height*scale)
  let img = page.thumbnail(of: size, for: .mediaBox)
  guard let tiff = img.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff), let png = rep.representation(using: .png, properties: [:]) else { continue }
  try? png.write(to: URL(fileURLWithPath: "\(outDir)/p\(p).png"))
}
