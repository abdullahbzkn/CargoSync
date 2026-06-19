import { useEffect, useState } from 'react';
import type { EdgeMetrics } from '../types/panel';

const EDGE_URL = import.meta.env.VITE_EDGE_URL ?? 'http://localhost:8000';

export function useEdgeMetrics(pollMs = 5000) {
  const [metrics, setMetrics] = useState<EdgeMetrics | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    const load = async () => {
      try {
        const response = await fetch(`${EDGE_URL}/metrics`);
        if (!active) return;
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}`);
        }
        const data = (await response.json()) as EdgeMetrics;
        setMetrics(data);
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

  return { metrics, error };
}
