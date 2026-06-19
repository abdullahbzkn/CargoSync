import { useCallback, useEffect, useState } from 'react';
import type { CreateExpectedLoadPayload, ExpectedLoadItem } from '../types/panel';

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:5095';

export function useExpectedLoads() {
  const [items, setItems] = useState<ExpectedLoadItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`${API_URL}/api/expected-loads`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = (await response.json()) as ExpectedLoadItem[];
      setItems(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Liste yüklenemedi');
    } finally {
      setLoading(false);
    }
  }, []);

  const create = useCallback(
    async (payload: CreateExpectedLoadPayload) => {
      setLoading(true);
      setError(null);
      setSuccess(null);
      try {
        const response = await fetch(`${API_URL}/api/expected-loads`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
        if (!response.ok) {
          const body = (await response.json().catch(() => null)) as { message?: string } | null;
          throw new Error(body?.message ?? `HTTP ${response.status}`);
        }
        setSuccess('Beklenen yük kaydedildi.');
        await load();
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Kayıt başarısız');
        throw err;
      } finally {
        setLoading(false);
      }
    },
    [load],
  );

  const remove = useCallback(
    async (id: string) => {
      setLoading(true);
      setError(null);
      try {
        const response = await fetch(`${API_URL}/api/expected-loads/${id}`, { method: 'DELETE' });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        await load();
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Silme başarısız');
      } finally {
        setLoading(false);
      }
    },
    [load],
  );

  const clearAll = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`${API_URL}/api/expected-loads/clear`, { method: 'DELETE' });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      await load();
      setSuccess('Bekleyen irsaliyeler temizlendi.');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Temizleme başarısız');
    } finally {
      setLoading(false);
    }
  }, [load]);

  useEffect(() => {
    void load();
  }, [load]);

  return { items, loading, error, success, load, create, remove, clearAll, setSuccess };
}
