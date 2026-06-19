import { useState } from 'react';
import type { PanelEvent } from '../types/alerts';
import { CameraStatusWidget } from '../components/CameraStatusWidget';
import { DemoControlPanel } from '../components/DemoControlPanel';
import { DemoJobWidget } from '../components/DemoJobWidget';
import { LastScanWidget } from '../components/LastScanWidget';
import { ReviewQueueWidget } from '../components/ReviewQueueWidget';
import { useAppLayout } from '../hooks/useAppLayout';
import { useEdgeMetrics } from '../hooks/useEdgeMetrics';
import { useReviewQueue } from '../hooks/useReviewQueue';
import { useScanSummary } from '../hooks/useScanSummary';
import { useWebcamCapture } from '../hooks/useWebcamCapture';

const statusClasses: Record<PanelEvent['status'], string> = {
  idle: 'from-slate-900 to-slate-950',
  match: 'from-emerald-700 to-emerald-900',
  mismatch: 'from-red-700 to-red-900 alarm-flash',
};

const statusTitle: Record<PanelEvent['status'], string> = {
  idle: 'Kapı Bekleniyor',
  match: 'Yükleme Onaylandı',
  mismatch: 'DUR!',
};

export function LiveScanPage() {
  const { panelEvent, unlock } = useAppLayout();
  const { summary, error: scanError } = useScanSummary();
  const { metrics, error: edgeError } = useEdgeMetrics();
  const { items, error: reviewError, loading, approve, reject } = useReviewQueue();
  const [shipmentNumber, setShipmentNumber] = useState('');
  const [batchNumber, setBatchNumber] = useState('');
  const webcam = useWebcamCapture(1000, {
    getShipmentNumber: () => shipmentNumber || undefined,
    getBatchNumber: () => batchNumber || undefined,
  });

  return (
    <div
      className={`flex flex-1 flex-col bg-gradient-to-b transition-colors duration-300 ${statusClasses[panelEvent.status]}`}
    >
      <main className="flex flex-1 flex-col items-center px-6 py-6">
        <div className="mb-6 w-full max-w-4xl overflow-hidden rounded-2xl border-4 border-slate-600 bg-black shadow-2xl">
          <div className="relative aspect-video w-full">
            <video
              ref={webcam.videoRef}
              className="h-full w-full object-cover"
              muted
              playsInline
            />
            <canvas ref={webcam.canvasRef} className="hidden" />
            {!webcam.active && (
              <div className="absolute inset-0 flex items-center justify-center bg-slate-950/80 text-slate-400">
                Kamera vizörü — Webcam Başlat ile canlı görüntü
              </div>
            )}
            <div className="pointer-events-none absolute inset-x-0 top-0 h-12 bg-gradient-to-b from-black/60 to-transparent" />
            <div className="pointer-events-none absolute inset-x-0 bottom-0 h-12 bg-gradient-to-t from-black/60 to-transparent" />
          </div>
        </div>

        <h1
          className={`mb-4 text-center text-7xl font-black tracking-tight md:text-8xl ${
            panelEvent.status === 'mismatch' ? 'animate-pulse' : ''
          }`}
        >
          {statusTitle[panelEvent.status]}
        </h1>

        {panelEvent.status === 'idle' && (
          <p className="mb-6 max-w-2xl text-center text-lg text-slate-300">
            Forklift kapıdan geçtiğinde sonuç burada görünecek. Webcam, video veya YouTube ile test
            başlatabilirsiniz.
          </p>
        )}

        {panelEvent.status !== 'idle' && (
          <div className="mb-6 max-w-2xl space-y-2 text-center">
            <p className="text-2xl font-semibold">{panelEvent.message}</p>
            <p className="text-lg opacity-90">
              Sevkiyat: {panelEvent.shipmentNumber} · Ürün: {panelEvent.productCode}
            </p>
          </div>
        )}

        <div className="w-full max-w-3xl" onClick={unlock}>
          <DemoControlPanel
            onUserInteract={unlock}
            webcam={webcam}
            hideWebcamPreview
            shipmentNumber={shipmentNumber}
            onShipmentNumberChange={setShipmentNumber}
            batchNumber={batchNumber}
            onBatchNumberChange={setBatchNumber}
          />
        </div>
      </main>

      <footer className="grid gap-4 border-t border-white/10 bg-black/20 p-4 md:grid-cols-2 lg:grid-cols-4">
        <LastScanWidget summary={summary} error={scanError} />
        <DemoJobWidget />
        <ReviewQueueWidget
          items={items}
          error={reviewError}
          loading={loading}
          onApprove={(id) => void approve(id)}
          onReject={(id) => void reject(id)}
        />
        <CameraStatusWidget metrics={metrics} error={edgeError} />
      </footer>
    </div>
  );
}
