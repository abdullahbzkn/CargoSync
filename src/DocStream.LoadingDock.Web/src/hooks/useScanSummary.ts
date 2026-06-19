import { useEffect, useState } from 'react';
import type { ScannedLoadSummary } from '../types/panel';

const API_URL = import.meta.env.VITE_API_URL;

export function useScanSummary(pollMs = 5000) {
  const [summary, setSummary] = useState<ScannedLoadSummary | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    const load = async () => {
      try {
        const response = await fetch(`${API_URL}/api/scanned-loads/latest`);
        if (!active) return;
        if (response.status === 404) {
          setSummary(null);
          setError(null);
          return;
        }
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}`);
        }
        const data = (await response.json()) as ScannedLoadSummary;
        setSummary(data);
        setError(null);
      } catch (err) {
        if (active) {
          setError(err instanceof Error ? err.message : 'Unknown error');
        }
      }
    };

    void load();
    const timer = window.setInterval(() => void load(), pollMs);
    return () => {
      active = false;
      window.clearInterval(timer);
    };
  }, [pollMs]);

  return { summary, error };
}
