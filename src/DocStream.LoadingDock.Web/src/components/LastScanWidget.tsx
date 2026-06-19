import type { ScannedLoadSummary } from '../types/panel';

interface LastScanWidgetProps {
  summary: ScannedLoadSummary | null;
  error: string | null;
}

export function LastScanWidget({ summary, error }: LastScanWidgetProps) {
  return (
    <div className="min-w-[220px] rounded-lg border border-slate-600 bg-slate-950/70 p-3 text-sm text-slate-100">
      <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-cyan-300">
        Son Tarama
      </div>
      {error && <div className="text-red-300">Hata: {error}</div>}
      {!error && !summary && <div className="text-slate-400">Henüz tarama yok</div>}
      {summary && (
        <div className="space-y-1 font-mono text-xs">
          <div className="text-base font-bold">{summary.matchResult}</div>
          <div>Sevkiyat: {summary.shipmentNumber}</div>
          <div>Ürün: {summary.productCode}</div>
          <div>Kamera: {summary.cameraId}</div>
        </div>
      )}
    </div>
  );
}
