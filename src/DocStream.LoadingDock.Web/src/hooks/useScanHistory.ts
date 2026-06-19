import { useCallback, useEffect, useState } from 'react';
import type { ScannedLoadHistoryItem } from '../types/panel';

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:5095';

export function useScanHistory(enabled = true, intervalMs = 5000) {
  const [items, setItems] = useState<ScannedLoadHistoryItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    if (!enabled) return;
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`${API_URL}/api/scanned-loads?limit=100`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = (await response.json()) as ScannedLoadHistoryItem[];
      setItems(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Geçmiş yüklenemedi');
    } finally {
      setLoading(false);
    }
  }, [enabled]);

  useEffect(() => {
    void load();
    if (!enabled) return;
    const timer = window.setInterval(() => void load(), intervalMs);
    return () => window.clearInterval(timer);
  }, [enabled, intervalMs, load]);

  return { items, loading, error, reload: load };
}
