import type { EdgeMetrics } from '../types/panel';

interface CameraStatusWidgetProps {
  metrics: EdgeMetrics | null;
  error: string | null;
}

export function CameraStatusWidget({ metrics, error }: CameraStatusWidgetProps) {
  return (
    <div className="min-w-[220px] rounded-lg border border-slate-600 bg-slate-950/70 p-3 text-sm text-slate-100">
      <div className="mb-2 text-xs font-semibold uppercase tracking-wider text-cyan-300">
        Kamera / Edge-AI
      </div>
      {error && <div className="text-red-300">Hata: {error}</div>}
      {metrics && (
        <div className="space-y-1 font-mono text-xs">
          <div className="flex items-center gap-2">
            <span
              className={`inline-block h-2 w-2 rounded-full ${
                metrics.rtspConnected ? 'bg-emerald-400' : 'bg-slate-500'
              }`}
            />
            RTSP: {metrics.rtspConnected ? 'Bağlı' : 'Kapalı'}
          </div>
          <div>OCR: {metrics.ocrEngine}</div>
          <div>Son OCR: {metrics.ocrLastDurationMs.toFixed(0)} ms</div>
          <div>Onay kuyruğu: {metrics.reviewQueueDepth}</div>
        </div>
      )}
    </div>
  );
}
