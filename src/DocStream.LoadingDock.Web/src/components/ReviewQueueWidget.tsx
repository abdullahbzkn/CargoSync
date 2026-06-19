import type { ReviewQueueItem } from '../types/panel';

interface ReviewQueueWidgetProps {
  items: ReviewQueueItem[];
  error: string | null;
  loading: boolean;
  onApprove: (id: string) => void;
  onReject: (id: string) => void;
}

export function ReviewQueueWidget({
  items,
  error,
  loading,
  onApprove,
  onReject,
}: ReviewQueueWidgetProps) {
  return (
    <div className="max-w-lg rounded-lg border border-slate-600 bg-slate-950/70 p-3 text-sm text-slate-100">
      <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-cyan-300">
        Operatör Onayı ({items.length})
      </div>
      {error && <div className="text-red-300">Hata: {error}</div>}
      {items.length === 0 && !error && <div className="text-slate-400">Bekleyen öğe yok</div>}
      <div className="space-y-2">
        {items.slice(0, 3).map((item) => (
          <div
            key={item.id}
            className="flex flex-wrap items-center justify-between gap-2 rounded border border-slate-700 p-2"
          >
            <span className="font-mono text-xs">
              {item.parsed.productCode} / {item.parsed.batchNumber} (
              {(item.confidence * 100).toFixed(0)}%)
            </span>
            <span className="flex gap-1">
              <button
                type="button"
                disabled={loading}
                onClick={() => onApprove(item.id)}
                className="rounded bg-emerald-600 px-2 py-1 text-xs font-semibold text-white disabled:opacity-50"
              >
                Onayla
              </button>
              <button
                type="button"
                disabled={loading}
                onClick={() => onReject(item.id)}
                className="rounded bg-red-700 px-2 py-1 text-xs font-semibold text-white disabled:opacity-50"
              >
                Reddet
              </button>
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
