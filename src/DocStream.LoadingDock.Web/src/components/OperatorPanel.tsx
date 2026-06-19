import type { PanelEvent } from '../types/alerts';
import type { EdgeMetrics, ReviewQueueItem, ScannedLoadSummary } from '../types/panel';
import { CameraStatusWidget } from './CameraStatusWidget';
import { DemoControlPanel } from './DemoControlPanel';
import { DemoJobWidget } from './DemoJobWidget';
import { LastScanWidget } from './LastScanWidget';
import { ReviewQueueWidget } from './ReviewQueueWidget';

interface OperatorPanelProps {
  connectionState: string;
  panelEvent: PanelEvent;
  scanSummary: ScannedLoadSummary | null;
  scanError: string | null;
  edgeMetrics: EdgeMetrics | null;
  edgeError: string | null;
  reviewItems: ReviewQueueItem[];
  reviewError: string | null;
  reviewLoading: boolean;
  muted: boolean;
  onToggleMute: () => void;
  onUserInteract: () => void;
  onApproveReview: (id: string) => void;
  onRejectReview: (id: string) => void;
}

const statusClasses: Record<PanelEvent['status'], string> = {
  idle: 'bg-slate-800 text-slate-100',
  match: 'bg-emerald-600 text-white',
  mismatch: 'bg-red-600 text-white alarm-flash',
};

const statusTitle: Record<PanelEvent['status'], string> = {
  idle: 'Kapı Bekleniyor',
  match: 'Yükleme Onaylandı',
  mismatch: 'DUR!',
};

export function OperatorPanel({
  connectionState,
  panelEvent,
  scanSummary,
  scanError,
  edgeMetrics,
  edgeError,
  reviewItems,
  reviewError,
  reviewLoading,
  muted,
  onToggleMute,
  onUserInteract,
  onApproveReview,
  onRejectReview,
}: OperatorPanelProps) {
  return (
    <div
      className={`relative flex min-h-screen flex-col transition-colors duration-300 ${statusClasses[panelEvent.status]}`}
    >
      <header className="flex items-center justify-between border-b border-white/10 px-6 py-4">
        <div>
          <p className="text-xs uppercase tracking-[0.25em] text-cyan-200/80">DocStream Loading Dock</p>
          <h2 className="text-lg font-semibold">Endüstriyel Kontrol Paneli</h2>
        </div>
        <div className="flex items-center gap-3 text-sm">
          <span className="rounded-full bg-black/20 px-3 py-1 font-mono">SignalR: {connectionState}</span>
          <button
            type="button"
            onClick={onToggleMute}
            className="rounded-md bg-black/30 px-3 py-1 font-medium hover:bg-black/40"
          >
            {muted ? 'Sesi Aç' : 'Sessiz'}
          </button>
        </div>
      </header>

      <main className="flex flex-1 flex-col items-center justify-center px-6 py-8 text-center">
        <h1 className="mb-4 text-6xl font-black tracking-tight md:text-7xl">
          {statusTitle[panelEvent.status]}
        </h1>

        {panelEvent.status === 'idle' && (
          <p className="max-w-2xl text-xl text-slate-200">
            Forklift kapıdan geçtiğinde sonuç burada görünecek. Demo panelinden webcam, video veya YouTube
            ile test başlatabilirsiniz.
          </p>
        )}

        {panelEvent.status !== 'idle' && (
          <div className="max-w-2xl space-y-3">
            <p className="text-2xl font-medium">{panelEvent.message}</p>
            <div className="text-lg opacity-90">
              <div>Sevkiyat: {panelEvent.shipmentNumber}</div>
              <div>Ürün: {panelEvent.productCode}</div>
            </div>
          </div>
        )}

        <div className="mt-8 w-full max-w-5xl">
          <DemoControlPanel onUserInteract={onUserInteract} />
        </div>
      </main>

      <footer className="grid gap-4 border-t border-white/10 p-4 md:grid-cols-2 lg:grid-cols-4">
        <LastScanWidget summary={scanSummary} error={scanError} />
        <DemoJobWidget />
        <ReviewQueueWidget
          items={reviewItems}
          error={reviewError}
          loading={reviewLoading}
          onApprove={onApproveReview}
          onReject={onRejectReview}
        />
        <CameraStatusWidget metrics={edgeMetrics} error={edgeError} />
      </footer>
    </div>
  );
}
