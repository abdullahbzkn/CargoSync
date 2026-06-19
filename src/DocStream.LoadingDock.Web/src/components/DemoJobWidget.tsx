import { useEffect, useState } from 'react';
import type { DemoJob } from '../types/panel';

const EDGE_URL = import.meta.env.VITE_EDGE_URL ?? 'http://localhost:8000';

export function DemoJobWidget() {
  const [job, setJob] = useState<DemoJob | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const load = async () => {
      try {
        const response = await fetch(`${EDGE_URL}/demo/jobs`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const jobs = (await response.json()) as DemoJob[];
        setJob(jobs[0] ?? null);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Job list failed');
      }
    };

    void load();
    const timer = window.setInterval(() => void load(), 5000);
    return () => window.clearInterval(timer);
  }, []);

  return (
    <div className="min-w-[220px] rounded-lg border border-slate-600 bg-slate-950/70 p-3 text-sm text-slate-100">
      <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-cyan-300">
        Son Demo Job
      </div>
      {error && <div className="text-red-300">Hata: {error}</div>}
      {!error && !job && <div className="text-slate-400">Henüz demo job yok</div>}
      {job && (
        <div className="space-y-1 font-mono text-xs">
          <div>
            {job.type} / {job.status}
          </div>
          <div>
            {job.framesProcessed}/{job.totalFrames || '?'} frame
          </div>
          <div className="h-1.5 overflow-hidden rounded bg-slate-700">
            <div
              className="h-full bg-cyan-400"
              style={{ width: `${Math.round((job.progress ?? 0) * 100)}%` }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
