import { useCallback, useEffect, useRef, useState } from 'react';
import type { DemoJob } from '../types/panel';

const EDGE_URL = import.meta.env.VITE_EDGE_URL ?? 'http://localhost:8000';
const DEFAULT_VIDEO_FPS = '3';

export function useDemoJob() {
  const [job, setJob] = useState<DemoJob | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const pollRef = useRef<number | null>(null);

  const stopPolling = useCallback(() => {
    if (pollRef.current !== null) {
      window.clearInterval(pollRef.current);
      pollRef.current = null;
    }
  }, []);

  const pollJob = useCallback(
    (jobId: string) => {
      stopPolling();
      pollRef.current = window.setInterval(async () => {
        try {
          const response = await fetch(`${EDGE_URL}/demo/jobs/${jobId}`);
          if (!response.ok) throw new Error(`HTTP ${response.status}`);
          const data = (await response.json()) as DemoJob;
          setJob(data);
          if (data.status === 'completed' || data.status === 'failed') {
            stopPolling();
            setLoading(false);
          }
        } catch (err) {
          setError(err instanceof Error ? err.message : 'Job poll failed');
          stopPolling();
          setLoading(false);
        }
      }, 1500);
    },
    [stopPolling],
  );

  const uploadVideo = useCallback(
    async (file: File, shipmentNumber?: string, batchNumber?: string, fps = DEFAULT_VIDEO_FPS) => {
      setLoading(true);
      setError(null);
      const form = new FormData();
      form.append('file', file);
      if (shipmentNumber) form.append('shipment_number', shipmentNumber);
      if (batchNumber) form.append('batch_number', batchNumber);
      form.append('fps', fps);

      try {
        const response = await fetch(`${EDGE_URL}/demo/video`, { method: 'POST', body: form });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = (await response.json()) as { jobId: string };
        pollJob(data.jobId);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Video upload failed');
        setLoading(false);
      }
    },
    [pollJob],
  );

  const submitYoutube = useCallback(
    async (url: string, shipmentNumber?: string, batchNumber?: string, fps = DEFAULT_VIDEO_FPS) => {
      setLoading(true);
      setError(null);
      const form = new FormData();
      form.append('url', url);
      if (shipmentNumber) form.append('shipment_number', shipmentNumber);
      if (batchNumber) form.append('batch_number', batchNumber);
      form.append('fps', fps);

      try {
        const response = await fetch(`${EDGE_URL}/demo/youtube`, { method: 'POST', body: form });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = (await response.json()) as { jobId: string };
        pollJob(data.jobId);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'YouTube job failed');
        setLoading(false);
      }
    },
    [pollJob],
  );

  useEffect(() => () => stopPolling(), [stopPolling]);

  return { job, error, loading, uploadVideo, submitYoutube };
}
