import { FormEvent, useState } from 'react';
import { useExpectedLoads } from '../hooks/useExpectedLoads';
import type { CreateExpectedLoadPayload } from '../types/panel';
import { FormatHintBox } from '../components/FormatHintBox';

const emptyForm: CreateExpectedLoadPayload = {
  shipmentNumber: '',
  productCode: '',
  batchNumber: '',
  quantity: 0,
};

export function ExpectedLoadsPage() {
  const { items, loading, error, success, create, remove, clearAll } = useExpectedLoads();
  const [form, setForm] = useState<CreateExpectedLoadPayload>(emptyForm);
  const [validationError, setValidationError] = useState<string | null>(null);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setValidationError(null);

    if (!form.shipmentNumber.trim() || !form.productCode.trim() || !form.batchNumber.trim()) {
      setValidationError('Sevkiyat, ürün kodu ve batch zorunludur.');
      return;
    }
    if (!form.quantity || form.quantity <= 0) {
      setValidationError('Miktar pozitif olmalıdır.');
      return;
    }

    try {
      await create({
        shipmentNumber: form.shipmentNumber.trim(),
        productCode: form.productCode.trim(),
        batchNumber: form.batchNumber.trim(),
        quantity: form.quantity,
      });
      setForm(emptyForm);
    } catch {
      // error state handled in hook
    }
  };

  return (
    <div className="flex-1 overflow-auto p-6">
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-white">İrsaliye Yönetimi</h2>
        <p className="text-slate-400">Beklenen yükleri girin, listeleyin veya temizleyin.</p>
      </div>

      <form
        onSubmit={(e) => void handleSubmit(e)}
        className="mb-8 max-w-3xl rounded-xl border border-slate-700 bg-slate-900 p-6"
      >
        <h3 className="mb-4 text-sm font-semibold uppercase tracking-wider text-cyan-300">
          Yeni Beklenen Yük
        </h3>
        <div className="grid gap-4 md:grid-cols-2">
          {(
            [
              ['shipmentNumber', 'Sevkiyat No', 'SHP-SUNUM-001'],
              ['productCode', 'Ürün Kodu', 'PAL-ALPHA'],
              ['batchNumber', 'Batch', 'BATCH-01'],
            ] as const
          ).map(([key, label, placeholder]) => (
            <label key={key} className="block text-sm">
              <span className="mb-1 block text-slate-300">{label}</span>
              <input
                className="w-full rounded-lg border border-slate-600 bg-slate-950 px-3 py-2 text-white focus:border-cyan-500 focus:outline-none"
                placeholder={placeholder}
                value={form[key]}
                onChange={(e) => setForm((prev) => ({ ...prev, [key]: e.target.value }))}
              />
            </label>
          ))}
          <label className="block text-sm">
            <span className="mb-1 block text-slate-300">Miktar</span>
            <input
              type="number"
              min={1}
              className="w-full rounded-lg border border-slate-600 bg-slate-950 px-3 py-2 text-white focus:border-cyan-500 focus:outline-none"
              placeholder="10"
              value={form.quantity || ''}
              onChange={(e) =>
                setForm((prev) => ({ ...prev, quantity: Number(e.target.value) || 0 }))
              }
            />
          </label>
        </div>
        {(validationError || error) && (
          <p className="mt-3 text-sm text-red-400">{validationError ?? error}</p>
        )}
        {success && <p className="mt-3 text-sm text-emerald-400">{success}</p>}
        <button
          type="submit"
          disabled={loading}
          className="mt-4 rounded-lg bg-cyan-500 px-5 py-2.5 font-semibold text-slate-950 hover:bg-cyan-400 disabled:opacity-50"
        >
          Kaydet
        </button>
        <FormatHintBox variant="expected" />
      </form>

      <div className="rounded-xl border border-slate-700 bg-slate-900">
        <div className="flex items-center justify-between border-b border-slate-700 px-4 py-3">
          <h3 className="font-semibold text-white">Bekleyen İrsaliyeler ({items.length})</h3>
          <button
            type="button"
            disabled={loading || items.length === 0}
            onClick={() => {
              if (window.confirm('Tüm bekleyen irsaliyeler silinsin mi?')) void clearAll();
            }}
            className="rounded-md bg-red-700 px-3 py-1.5 text-sm font-medium text-white hover:bg-red-600 disabled:opacity-50"
          >
            Tümünü Temizle
          </button>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[720px] text-left text-sm">
            <thead className="bg-slate-950/60 text-xs uppercase tracking-wider text-slate-400">
              <tr>
                <th className="px-4 py-3">Sevkiyat</th>
                <th className="px-4 py-3">Ürün</th>
                <th className="px-4 py-3">Batch</th>
                <th className="px-4 py-3">Miktar</th>
                <th className="px-4 py-3">Durum</th>
                <th className="px-4 py-3">Tarih</th>
                <th className="px-4 py-3">İşlem</th>
              </tr>
            </thead>
            <tbody>
              {items.length === 0 && (
                <tr>
                  <td colSpan={7} className="px-4 py-8 text-center text-slate-500">
                    Bekleyen irsaliye yok
                  </td>
                </tr>
              )}
              {items.map((item) => (
                <tr key={item.id} className="border-t border-slate-800 hover:bg-slate-800/40">
                  <td className="px-4 py-3 font-mono">{item.shipmentNumber}</td>
                  <td className="px-4 py-3 font-mono">{item.productCode}</td>
                  <td className="px-4 py-3 font-mono">{item.batchNumber}</td>
                  <td className="px-4 py-3">{item.quantity}</td>
                  <td className="px-4 py-3">
                    <span className="rounded-full bg-amber-500/20 px-2 py-0.5 text-amber-300">
                      {item.status}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-slate-400">
                    {new Date(item.createdAt).toLocaleString()}
                  </td>
                  <td className="px-4 py-3">
                    <button
                      type="button"
                      disabled={loading}
                      onClick={() => {
                        if (window.confirm('Bu irsaliye silinsin mi?')) void remove(item.id);
                      }}
                      className="rounded bg-slate-700 px-2 py-1 text-xs font-medium hover:bg-red-700"
                    >
                      Sil
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
