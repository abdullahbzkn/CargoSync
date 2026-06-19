import { useCallback, useEffect, useState } from 'react';
import type { ReviewQueueItem } from '../types/panel';

const EDGE_URL = import.meta.env.VITE_EDGE_URL ?? 'http://localhost:8000';

export function useReviewQueue(pollMs = 5000) {
  const [items, setItems] = useState<ReviewQueueItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const load = useCallback(async () => {
    try {
      const response = await fetch(`${EDGE_URL}/review-queue`);
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      const data = (await response.json()) as ReviewQueueItem[];
      setItems(data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    }
  }, []);

  useEffect(() => {
    let active = true;

    const tick = async () => {
      if (!active) return;
      await load();
    };

    void tick();
    const timer = window.setInterval(() => void tick(), pollMs);
    return () => {
      active = false;
      window.clearInterval(timer);
    };
  }, [load, pollMs]);

  const approve = async (id: string) => {
    setLoading(true);
    try {
      const response = await fetch(`${EDGE_URL}/review-queue/${id}/approve`, { method: 'POST' });
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      await load();
    } finally {
      setLoading(false);
    }
  };

  const reject = async (id: string) => {
    setLoading(true);
    try {
      const response = await fetch(`${EDGE_URL}/review-queue/${id}/reject`, { method: 'POST' });
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      await load();
    } finally {
      setLoading(false);
    }
  };

  return { items, error, loading, approve, reject, refresh: load };
}
