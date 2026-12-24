// Render a content-model JSON into a clean A4 Word document with docx-js.
// Usage: node build_docx.js content.json out.docx
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, Header, Footer, AlignmentType,
  LevelFormat, HeadingLevel, BorderStyle, WidthType, ShadingType, PageNumber, PageBreak, VerticalAlign,
  TableLayoutType,
} = require("docx");

const [, , inPath, outPath] = process.argv;
const C = JSON.parse(fs.readFileSync(inPath, "utf8"));

// ---- design tokens -------------------------------------------------------------------------
const FONT = "Calibri";
const MONO = "Consolas";
const COL = {
  ink: "1F2933", muted: "5B6772", head: "16385E", accent: "1F6FB2", rule: "C9D3DD",
  zebra: "F5F8FB", headFill: "16385E", headText: "FFFFFF", codeFill: "F1F4F8",
  ok: { bar: "2E8B57", fill: "EAF6EF" }, warn: { bar: "C77700", fill: "FFF4E0" },
  info: { bar: "1F6FB2", fill: "EAF2FA" }, bad: { bar: "B3261E", fill: "FBEAE9" },
  kpiFill: "EAF2FA",
};
const PAGE_W = 11906, PAGE_H = 16838, MARGIN = 1134;
const CONTENT_W = PAGE_W - 2 * MARGIN; // 9638 DXA

// ---- inline markup: **bold**, `code` ---------------------------------------------------------
function runs(text, base = {}) {
  // bold via ** ** (outer), inline `code` and *italics* nested inside
  const out = [];
  String(text).split("**").forEach((seg, i) => {
    const bold = i % 2 === 1;
    const re = /(\*[^*\s][^*]*\*|`[^`]+`)/g;
    let last = 0, m;
    const push = (t, extra = {}) => {
      if (t) out.push(new TextRun({ text: t, font: FONT, ...base, ...(bold ? { bold: true } : {}), ...extra }));
    };
    while ((m = re.exec(seg)) !== null) {
      push(seg.slice(last, m.index));
      const tok = m[0];
      if (tok.startsWith("`")) push(tok.slice(1, -1), { font: MONO, size: (base.size || 21) - 2, color: "9A3412" });
      else push(tok.slice(1, -1), { italics: true });
      last = m.index + tok.length;
    }
    push(seg.slice(last));
  });
  return out;
}

const P = (text, opts = {}) =>
  new Paragraph({
    spacing: { after: opts.after ?? 120, line: 276 }, alignment: opts.align,
    keepNext: opts.keepNext, children: runs(text, { size: opts.size || 21, color: opts.color || COL.ink, bold: opts.bold }),
  });

const H1 = (t) =>
  new Paragraph({
    heading: HeadingLevel.HEADING_1, keepNext: true, spacing: { before: 360, after: 140 },
    border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: COL.rule, space: 4 } },
    children: [new TextRun({ text: t, font: FONT, size: 32, bold: true, color: COL.head })],
  });
const H2 = (t) =>
  new Paragraph({
    heading: HeadingLevel.HEADING_2, keepNext: true, spacing: { before: 240, after: 100 },
    children: [new TextRun({ text: t, font: FONT, size: 25, bold: true, color: COL.accent })],
  });
const H3 = (t) =>
  new Paragraph({
    heading: HeadingLevel.HEADING_3, keepNext: true, spacing: { before: 180, after: 80 },
    children: [new TextRun({ text: t, font: FONT, size: 22, bold: true, color: COL.head })],
  });

const cellBorder = { style: BorderStyle.SINGLE, size: 4, color: COL.rule };
const borders = { top: cellBorder, bottom: cellBorder, left: cellBorder, right: cellBorder };
const noBorder = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const noBorders = { top: noBorder, bottom: noBorder, left: noBorder, right: noBorder };

function scaleWidths(rel, total) {
  const sum = rel.reduce((a, b) => a + b, 0);
  const w = rel.map((r) => Math.floor((r / sum) * total));
  w[w.length - 1] += total - w.reduce((a, b) => a + b, 0);
  return w;
}

function table(b) {
  const widths = scaleWidths(b.widths, CONTENT_W);
  const fs = (b.fontSize || 9) * 2;
  const align = b.align || [];
  const mk = (txt, i, isHead, zebra) =>
    new TableCell({
      width: { size: widths[i], type: WidthType.DXA }, borders, verticalAlign: VerticalAlign.CENTER,
      margins: { top: 50, bottom: 50, left: 90, right: 90 },
      shading: isHead ? { type: ShadingType.CLEAR, fill: COL.headFill, color: "auto" }
        : zebra ? { type: ShadingType.CLEAR, fill: COL.zebra, color: "auto" } : undefined,
      children: [new Paragraph({
        alignment: align[i] === "r" ? AlignmentType.RIGHT : align[i] === "c" ? AlignmentType.CENTER : AlignmentType.LEFT,
        spacing: { after: 0, line: 252 },
        children: runs(txt, { size: fs, bold: isHead ? true : undefined, color: isHead ? COL.headText : COL.ink }),
      })],
    });
  const rows = b.noHeader ? [] : [new TableRow({ tableHeader: true, cantSplit: true, children: b.header.map((h, i) => mk(h, i, true, false)) })];
  b.rows.forEach((r, ri) => rows.push(new TableRow({ cantSplit: true, children: r.map((c, i) => mk(c, i, false, b.zebra !== false && ri % 2 === 1)) })));
  return [new Table({ width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: widths, rows }), new Paragraph({ spacing: { after: b.gap ?? 120 }, children: [] })];
}

function callout(b) {
  const tone = COL[b.tone || "info"];
  const kids = [];
  if (b.title) kids.push(new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: b.title, bold: true, font: FONT, size: 22, color: tone.bar })] }));
  (Array.isArray(b.text) ? b.text : [b.text]).forEach((t) => kids.push(P(t, { after: 60, size: 21 })));
  return [new Table({
    width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: [CONTENT_W],
    rows: [new TableRow({ cantSplit: true, children: [new TableCell({
      width: { size: CONTENT_W, type: WidthType.DXA },
      borders: { top: noBorder, bottom: noBorder, right: noBorder, left: { style: BorderStyle.SINGLE, size: 24, color: tone.bar } },
      shading: { type: ShadingType.CLEAR, fill: tone.fill, color: "auto" },
      margins: { top: 100, bottom: 80, left: 180, right: 160 }, children: kids })] })],
  }), new Paragraph({ spacing: { after: 120 }, children: [] })];
}

function kpis(b) {
  const n = b.items.length;
  const gap = 120;
  const w = Math.floor((CONTENT_W - gap * (n - 1)) / n);
  const widths = [];
  const cells = [];
  b.items.forEach((k, i) => {
    cells.push(new TableCell({
      width: { size: w, type: WidthType.DXA }, borders: noBorders,
      shading: { type: ShadingType.CLEAR, fill: COL.kpiFill, color: "auto" },
      margins: { top: 140, bottom: 120, left: 140, right: 120 },
      children: [
        new Paragraph({ spacing: { after: 20 }, children: [new TextRun({ text: k.value, bold: true, font: FONT, size: 44, color: k.color || COL.accent })] }),
        new Paragraph({ spacing: { after: 20 }, children: [new TextRun({ text: k.label, bold: true, font: FONT, size: 19, color: COL.head })] }),
        new Paragraph({ spacing: { after: 0 }, children: [new TextRun({ text: k.note || "", font: FONT, size: 17, color: COL.muted })] }),
      ],
    }));
    widths.push(w);
    if (i < n - 1) {
      cells.push(new TableCell({ width: { size: gap, type: WidthType.DXA }, borders: noBorders, children: [new Paragraph({ children: [] })] }));
      widths.push(gap);
    }
  });
  return [new Table({ width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA }, columnWidths: widths, rows: [new TableRow({ cantSplit: true, children: cells })] }),
    new Paragraph({ spacing: { after: 160 }, children: [] })];
}

function code(b) {
  return String(b.text).split("\n").map((ln, i, a) =>
    new Paragraph({
      spacing: { after: 0, line: 252 }, keepLines: true, keepNext: i < a.length - 1,
      shading: { type: ShadingType.CLEAR, fill: COL.codeFill, color: "auto" },
      indent: { left: 120, right: 120 },
      children: [new TextRun({ text: ln === "" ? " " : ln, font: MONO, size: 18, color: "23303C" })],
    })).concat([new Paragraph({ spacing: { after: 140 }, children: [] })]);
}

function block(b) {
  switch (b.t) {
    case "p": return [P(b.text, { bold: b.bold, size: b.size, color: b.color, after: b.after })];
    case "h2": return [H2(b.text)];
    case "h3": return [H3(b.text)];
    case "bullets": return b.items.map((t) => new Paragraph({ numbering: { reference: "bul", level: 0 }, spacing: { after: 70, line: 270 }, children: runs(t, { size: 21, color: COL.ink }) }));
    case "numbered": return b.items.map((t) => new Paragraph({ numbering: { reference: b.ref || "num", level: 0 }, spacing: { after: 70, line: 270 }, children: runs(t, { size: 21, color: COL.ink }) }));
    case "table": return table(b);
    case "callout": return callout(b);
    case "kpis": return kpis(b);
    case "code": return code(b);
    case "pagebreak": return [new Paragraph({ children: [new PageBreak()] })];
    default: throw new Error("unknown block type " + b.t);
  }
}

// ---- assemble ------------------------------------------------------------------------------
const children = [];
children.push(new Paragraph({ spacing: { before: 600, after: 60 }, children: [new TextRun({ text: C.kicker || "", font: FONT, size: 20, bold: true, color: COL.accent, characterSpacing: 40 })] }));
children.push(new Paragraph({ spacing: { after: 120 }, children: [new TextRun({ text: C.title, font: FONT, size: 52, bold: true, color: COL.head })] }));
children.push(new Paragraph({ spacing: { after: 160 }, children: [new TextRun({ text: C.subtitle, font: FONT, size: 26, color: COL.muted })] }));
children.push(new Paragraph({
  spacing: { after: 240 }, border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: COL.accent, space: 8 } },
  children: [new TextRun({ text: C.meta, font: FONT, size: 18, color: COL.muted })],
}));
for (const s of C.sections) {
  if (s.pageBreakBefore) children.push(new Paragraph({ children: [new PageBreak()] }));
  children.push(H1(s.h1));
  for (const b of s.blocks) children.push(...block(b));
}

const doc = new Document({
  creator: "FLUID Industry Models", title: C.title, description: C.subtitle,
  styles: {
    default: { document: { run: { font: FONT, size: 21, color: COL.ink } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { size: 32, bold: true, font: FONT, color: COL.head }, paragraph: { spacing: { before: 360, after: 140 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { size: 25, bold: true, font: FONT, color: COL.accent }, paragraph: { spacing: { before: 240, after: 100 }, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true, run: { size: 22, bold: true, font: FONT, color: COL.head }, paragraph: { spacing: { before: 180, after: 80 }, outlineLevel: 2 } },
    ],
  },
  numbering: {
    config: [
      { reference: "bul", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
      { reference: "num", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 320 } } } }] },
      { reference: "num2", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 320 } } } }] },
      { reference: "num3", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 320 } } } }] },
    ],
  },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: PAGE_H }, margin: { top: MARGIN, right: MARGIN, bottom: MARGIN + 200, left: MARGIN } } },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: C.header || C.title, font: FONT, size: 16, color: COL.muted })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
      new TextRun({ text: "Page ", font: FONT, size: 16, color: COL.muted }),
      new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16, color: COL.muted }),
      new TextRun({ text: " of ", font: FONT, size: 16, color: COL.muted }),
      new TextRun({ children: [PageNumber.TOTAL_PAGES], font: FONT, size: 16, color: COL.muted }),
    ] })] }) },
    children,
  }],
});

Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(outPath, buf); console.log("wrote", outPath, buf.length, "bytes"); });
