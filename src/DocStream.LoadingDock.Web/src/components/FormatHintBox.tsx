export function FormatHintBox({ variant }: { variant: 'expected' | 'scan' }) {
  if (variant === 'expected') {
    return (
      <div className="mt-4 rounded-lg border border-slate-700 bg-slate-950/60 p-4 text-sm text-slate-300">
        <p className="mb-2 font-semibold text-cyan-300">Okunabilir format (irsaliye / palet)</p>
        <p className="font-mono text-xs leading-relaxed text-slate-400">
          İrsaliye: Sevkiyat: SHP-XXX
          <br />
          PAL-YYY BATCH-ZZZ Miktar: N
          <br />
          <br />
          Palet: SHP-XXX PAL-YYY BATCH-ZZZ QTY: N
        </p>
        <p className="mt-2 text-xs text-slate-500">
          Sabit şablon yok; OCR metinde SHP-, PAL-, BATCH- ve Miktar/QTY desenlerini arar. Sevkiyat
          no karakter karakter eşleşmelidir.
        </p>
      </div>
    );
  }

  return (
    <div className="mt-3 rounded-lg border border-slate-700 bg-slate-950/60 p-3 text-xs text-slate-400">
      <p className="mb-1 font-semibold text-cyan-300">Palet formatı</p>
      <p className="font-mono">SHP-XXX PAL-YYY BATCH-ZZZ QTY: N</p>
      <p className="mt-1 text-slate-500">
        Sevkiyat ve batch alanları webcam/video için override sağlar; ürün ve miktar görüntüden
        okunmalıdır. Gerçek etiket: D4567E90 11322-JJ 150 gibi serbest metin de desteklenir.
      </p>
    </div>
  );
}
