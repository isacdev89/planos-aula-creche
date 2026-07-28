const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  AlignmentType, BorderStyle, WidthType, ShadingType, VerticalAlign,
  PageOrientation
} = require('docx');
const fs = require('fs');

// Read plano data from args
const dadosPath = process.argv[2];
const outputPath = process.argv[3];
const dados = JSON.parse(fs.readFileSync(dadosPath, 'utf8'));

// ── helpers ──────────────────────────────────────────────────────────────────
const borda = { style: BorderStyle.SINGLE, size: 4, color: '000000' };
const bordas = { top: borda, bottom: borda, left: borda, right: borda };
const bordaNone = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const margens = { top: 60, bottom: 60, left: 100, right: 60 };

function p(texts, opts = {}) {
  const runs = Array.isArray(texts) ? texts : [{ text: texts, bold: false }];
  return new Paragraph({
    alignment: opts.align || AlignmentType.LEFT,
    spacing: { before: 0, after: 0 },
    children: runs.map(r =>
      new TextRun({
        text: r.text || '',
        bold: r.bold || false,
        size: 18,        // 9pt
        font: 'Arial',
      })
    )
  });
}

function cell(content, opts = {}) {
  const paragraphs = Array.isArray(content) ? content : [p(content, { align: opts.align })];
  return new TableCell({
    width: { size: opts.w || 1000, type: WidthType.DXA },
    columnSpan: opts.span || 1,
    rowSpan: opts.rowSpan || 1,
    borders: bordas,
    margins: margens,
    verticalAlign: VerticalAlign.CENTER,
    shading: opts.shading
      ? { fill: opts.shading, type: ShadingType.CLEAR }
      : undefined,
    children: paragraphs,
  });
}

// ── Column widths (matching original: 1525+1909+3366+2693+2135+2542+1927 = 16097 ≈ 16104)
const C = [1525, 1909, 3366, 2693, 2135, 2542, 1927];
const TOTAL = C.reduce((a, b) => a + b, 0); // 16097

// ── Header cells reusable style
function headerCell(text, w, span) {
  return cell([p([{ text, bold: true }], { align: 'center' })], { w, span, shading: 'FFFFFF' });
}

// ── Build activity rows ───────────────────────────────────────────────────────
function buildAtividadeRows(dia, dataStr, atividades) {
  const rows = [];
  const nAtiv = atividades.length;

  atividades.forEach((at, idx) => {
    const isFirst = idx === 0;
    const rowCells = [];

    // Col 1: Data/Período — rowspan across all activities of this day
    if (isFirst) {
      rowCells.push(new TableCell({
        width: { size: C[0], type: WidthType.DXA },
        rowSpan: nAtiv,
        borders: bordas,
        margins: margens,
        verticalAlign: VerticalAlign.CENTER,
        children: [
          p([{ text: dia, bold: true }], { align: 'center' }),
          p(''),
          p(dataStr, { align: 'center' }),
        ],
      }));
    }

    // Col 2: Código alfanumérico
    rowCells.push(cell(at.codigo || '', { w: C[1], align: 'center' }));

    // Col 3: Objetivos
    rowCells.push(cell(at.objetivos || '', { w: C[2] }));

    // Col 4: Campo de Experiências
    rowCells.push(cell(at.campo_experiencias || '', { w: C[3] }));

    // Col 5: Aspectos Experienciais
    rowCells.push(cell(at.aspectos_experienciais || '', { w: C[4] }));

    // Col 6: Experiências pensadas
    rowCells.push(cell(at.experiencias_pensadas || '', { w: C[5] }));

    // Col 7: Recursos
    rowCells.push(cell(at.recursos || '', { w: C[6] }));

    rows.push(new TableRow({ children: rowCells }));
  });

  // If no atividades, still render empty row
  if (nAtiv === 0) {
    rows.push(new TableRow({
      children: [
        cell([p([{ text: dia, bold: true }], { align: 'center' })], { w: C[0] }),
        cell('', { w: C[1] }),
        cell('', { w: C[2] }),
        cell('', { w: C[3] }),
        cell('', { w: C[4] }),
        cell('', { w: C[5] }),
        cell('', { w: C[6] }),
      ]
    }));
  }
  return rows;
}

// ── Group activities by day ───────────────────────────────────────────────────
const diasOrdem = ['segunda', 'terca', 'quarta', 'quinta', 'sexta', 'sabado'];
const diasLabel = {
  segunda: 'Segunda', terca: 'Terça', quarta: 'Quarta',
  quinta: 'Quinta', sexta: 'Sexta', sabado: 'Sábado'
};
const gruposPorDia = {};
diasOrdem.forEach(d => { gruposPorDia[d] = []; });
(dados.atividades || []).forEach(at => {
  if (!gruposPorDia[at.dia_semana]) gruposPorDia[at.dia_semana] = [];
  gruposPorDia[at.dia_semana].push(at);
});

// ── Main table rows ───────────────────────────────────────────────────────────
const tableRows = [];

// ROW 1: Escola (full width)
tableRows.push(new TableRow({
  children: [new TableCell({
    width: { size: TOTAL, type: WidthType.DXA },
    columnSpan: 7,
    borders: bordas,
    margins: margens,
    children: [p([
      { text: 'Escola Municipal: ', bold: true },
      { text: dados.escola || '' }
    ])]
  })]
}));

// ROW 2: Fase + Período
tableRows.push(new TableRow({
  children: [new TableCell({
    width: { size: TOTAL, type: WidthType.DXA },
    columnSpan: 7,
    borders: bordas,
    margins: margens,
    children: [
      p([{ text: 'Fase Creche: ', bold: true }, { text: dados.fase_creche || '' }]),
      p(dados.maternal_opcoes || ''),
      p([{ text: 'Fase Pré-escola: Crianças pequenas', bold: true },
         { text: '      ' },
         { text: dados.periodo_label || '' },
         { text: '      ' },
         { text: 'Período: ' },
         { text: dados.data_inicio || '' },
         { text: ' à ' },
         { text: dados.data_fim || '' }
      ]),
    ]
  })]
}));

// ROW 3: Educadoras + Projeto
tableRows.push(new TableRow({
  children: [new TableCell({
    width: { size: TOTAL, type: WidthType.DXA },
    columnSpan: 7,
    borders: bordas,
    margins: margens,
    children: [p([
      { text: 'Educadora: ', bold: true },
      { text: dados.educadoras || '' },
      { text: '                                          Projeto Desenvolvido: ', bold: false },
      { text: dados.projeto || '' }
    ])]
  })]
}));

// ROW 4: Eixos norteadores
tableRows.push(new TableRow({
  children: [new TableCell({
    width: { size: TOTAL, type: WidthType.DXA },
    columnSpan: 7,
    borders: bordas,
    margins: margens,
    children: [p([
      { text: 'Eixos norteadores: ', bold: true },
      { text: dados.eixos || 'As Interações e as Brincadeiras.' }
    ])]
  })]
}));

// ROW 5: Direitos de aprendizagem
tableRows.push(new TableRow({
  children: [new TableCell({
    width: { size: TOTAL, type: WidthType.DXA },
    columnSpan: 7,
    borders: bordas,
    margins: margens,
    children: [
      p([{ text: 'Direitos de aprendizagem: ', bold: true }, { text: dados.direitos || '' }]),
      p('Procurem assegurar, na Educação Infantil, as condições para que as crianças aprendam em situações nas quais possam desempenhar um papel ativo em ambientes que as convidem a vivenciar desafios (BNCC).'),
    ]
  })]
}));

// ROW 6: Column headers
tableRows.push(new TableRow({
  tableHeader: true,
  children: [
    headerCell('Data\nPeríodo', C[0], 1),
    headerCell('Códigos\nAlfanuméricos', C[1], 1),
    headerCell('Objetivos de aprendizagem e desenvolvimento', C[2], 1),
    headerCell('Campos de Experiências', C[3], 1),
    headerCell('Aspectos Experienciais', C[4], 1),
    headerCell('Experiências pensadas para e com as crianças', C[5], 1),
    headerCell('Recursos', C[6], 1),
  ]
}));

// ROW 7+: Activity rows per day
diasOrdem.forEach(dia => {
  const ativs = gruposPorDia[dia];
  if (ativs.length === 0) return;
  // Find date string
  const dataStr = ativs[0].data_display || '';
  const atividadeRows = buildAtividadeRows(diasLabel[dia], dataStr, ativs);
  atividadeRows.forEach(r => tableRows.push(r));
});

// ROW: Empty rows (5 blank rows like original)
for (let i = 0; i < 5; i++) {
  tableRows.push(new TableRow({
    height: { value: 400, rule: 'atLeast' },
    children: [
      cell('', { w: C[0] }), cell('', { w: C[1] }), cell('', { w: C[2] }),
      cell('', { w: C[3] }), cell('', { w: C[4] }), cell('', { w: C[5] }), cell('', { w: C[6] }),
    ]
  }));
}

// ROW: Footer — Gestora / Pedagoga / Apoio
tableRows.push(new TableRow({
  children: [new TableCell({
    width: { size: TOTAL, type: WidthType.DXA },
    columnSpan: 7,
    borders: bordas,
    margins: margens,
    children: [p([
      { text: 'Gestora: ', bold: true },
      { text: dados.gestor || '' },
      { text: '                          Pedagoga: ', bold: false },
      { text: '  ' },
      { text: dados.pedagoga || '' },
      { text: '                        Apoio Pedagógico: ', bold: false },
      { text: dados.apoio || '' }
    ])]
  })]
}));

// ── Document ──────────────────────────────────────────────────────────────────
const doc = new Document({
  styles: {
    default: {
      document: { run: { font: 'Arial', size: 18 } }
    }
  },
  sections: [{
    properties: {
      page: {
        size: { width: 16838, height: 11906, orientation: PageOrientation.LANDSCAPE },
        margin: { top: 720, right: 720, bottom: 720, left: 720 }
      }
    },
    children: [
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 0, after: 120 },
        children: [new TextRun({
          text: `FICHA DE PLANEJAMENTO SEMANAL - ${dados.ano || 2025}`,
          bold: true, size: 20, font: 'Arial'
        })]
      }),
      new Table({
        width: { size: TOTAL, type: WidthType.DXA },
        columnWidths: C,
        rows: tableRows,
      })
    ]
  }]
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(outputPath, buf);
  console.log('OK');
});
