import { useScanHistory } from '../hooks/useScanHistory';

function rowClass(matchResult: string) {
  if (matchResult === 'Match') {
    return 'bg-emerald-950/40 border-l-4 border-emerald-500';
  }
  if (matchResult === 'Mismatch') {
    return 'bg-red-950/40 border-l-4 border-red-500';
  }
  return 'border-l-4 border-slate-600';
}

export function HistoryPage() {
  const { items, loading, error, reload } = useScanHistory(true);

  return (
    <div className="flex-1 overflow-auto p-6">
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-white">İşlem Geçmişi</h2>
          <p className="text-slate-400">Kapıdan geçen tüm taramalar — Match yeşil, Mismatch kırmızı.</p>
        </div>
        <button
          type="button"
          onClick={() => void reload()}
          disabled={loading}
          className="rounded-lg bg-slate-800 px-4 py-2 text-sm font-medium hover:bg-slate-700 disabled:opacity-50"
        >
          Yenile
        </button>
      </div>

      {error && <p className="mb-4 text-sm text-red-400">Hata: {error}</p>}

      <div className="overflow-hidden rounded-xl border border-slate-700 bg-slate-900">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[900px] text-left text-sm">
            <thead className="bg-slate-950/60 text-xs uppercase tracking-wider text-slate-400">
              <tr>
                <th className="px-4 py-3">Zaman</th>
                <th className="px-4 py-3">Sevkiyat</th>
                <th className="px-4 py-3">Ürün</th>
                <th className="px-4 py-3">Batch</th>
                <th className="px-4 py-3">Kamera</th>
                <th className="px-4 py-3">Sonuç</th>
                <th className="px-4 py-3">Mesaj</th>
              </tr>
            </thead>
            <tbody>
              {items.length === 0 && !loading && (
                <tr>
                  <td colSpan={7} className="px-4 py-12 text-center text-slate-500">
                    Henüz tarama kaydı yok
                  </td>
                </tr>
              )}
              {items.map((item) => (
                <tr key={item.id} className={`border-t border-slate-800 ${rowClass(item.matchResult)}`}>
                  <td className="px-4 py-3 font-mono text-slate-300">
                    {new Date(item.capturedAt).toLocaleString()}
                  </td>
                  <td className="px-4 py-3 font-mono">{item.shipmentNumber}</td>
                  <td className="px-4 py-3 font-mono">{item.productCode}</td>
                  <td className="px-4 py-3 font-mono">{item.batchNumber}</td>
                  <td className="px-4 py-3 font-mono text-slate-400">{item.cameraId}</td>
                  <td className="px-4 py-3">
                    <span
                      className={`rounded-full px-2 py-0.5 text-xs font-bold ${
                        item.matchResult === 'Match'
                          ? 'bg-emerald-500/20 text-emerald-300'
                          : item.matchResult === 'Mismatch'
                            ? 'bg-red-500/20 text-red-300'
                            : 'bg-slate-500/20 text-slate-300'
                      }`}
                    >
                      {item.matchResult}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-slate-300">{item.message}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
