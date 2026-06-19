import { useRef, useState } from 'react';
import type { DemoJob } from '../types/panel';
import { useDemoJob } from '../hooks/useDemoJob';
import { useWebcamCapture } from '../hooks/useWebcamCapture';
import { FormatHintBox } from './FormatHintBox';

interface DemoControlPanelProps {
  onUserInteract: () => void;
  webcam?: ReturnType<typeof useWebcamCapture>;
  hideWebcamPreview?: boolean;
  shipmentNumber?: string;
  onShipmentNumberChange?: (value: string) => void;
  batchNumber?: string;
  onBatchNumberChange?: (value: string) => void;
}

function JobProgress({ job }: { job: DemoJob | null }) {
  if (!job) return null;

  const metadata = job.results.find((item) => item.metadata)?.metadata as
    | {
        framesScored?: number;
        framesSelected?: number;
        bestRawOcrText?: string;
        bestSharpness?: number;
      }
    | undefined;

  return (
    <div className="mt-3 rounded-lg border border-slate-600 bg-slate-900/80 p-3 text-xs font-mono text-slate-200">
      <div className="mb-1 flex justify-between">
        <span>
          Job {job.jobId.slice(0, 8)} ({job.type})
        </span>
        <span>{job.status}</span>
      </div>
      <div className="h-2 overflow-hidden rounded bg-slate-700">
        <div
          className="h-full bg-cyan-400 transition-all"
          style={{ width: `${Math.round((job.progress ?? 0) * 100)}%` }}
        />
      </div>
      <div className="mt-1 text-slate-400">
        {job.framesProcessed}/{job.totalFrames || '?'} frame
        {job.error ? ` | Hata: ${job.error}` : ''}
      </div>
      {metadata && (
        <div className="mt-2 text-slate-500">
          {metadata.framesScored} kare tarandı, {metadata.framesSelected} en net seçildi
          {metadata.bestSharpness !== undefined ? ` (netlik ${metadata.bestSharpness})` : ''}
          {metadata.bestRawOcrText ? ` | OCR: ${metadata.bestRawOcrText.slice(0, 80)}` : ''}
        </div>
      )}
    </div>
  );
}

export function DemoControlPanel(props: DemoControlPanelProps) {
  if (props.webcam) {
    return <DemoControlPanelContent {...props} webcam={props.webcam} />;
  }
  return <DemoControlPanelWithWebcam {...props} />;
}

function DemoControlPanelWithWebcam(props: Omit<DemoControlPanelProps, 'webcam'>) {
  const [shipmentNumber, setShipmentNumber] = useState(props.shipmentNumber ?? '');
  const [batchNumber, setBatchNumber] = useState(props.batchNumber ?? '');
  const resolvedShipment = props.shipmentNumber ?? shipmentNumber;
  const resolvedBatch = props.batchNumber ?? batchNumber;
  const setResolvedShipment = props.onShipmentNumberChange ?? setShipmentNumber;
  const setResolvedBatch = props.onBatchNumberChange ?? setBatchNumber;
  const webcam = useWebcamCapture(1000, {
    getShipmentNumber: () => resolvedShipment || undefined,
    getBatchNumber: () => resolvedBatch || undefined,
  });

  return (
    <DemoControlPanelContent
      {...props}
      webcam={webcam}
      shipmentNumber={resolvedShipment}
      onShipmentNumberChange={setResolvedShipment}
      batchNumber={resolvedBatch}
      onBatchNumberChange={setResolvedBatch}
    />
  );
}

function DemoControlPanelContent({
  onUserInteract,
  webcam,
  hideWebcamPreview = false,
  shipmentNumber: controlledShipment,
  onShipmentNumberChange,
  batchNumber: controlledBatch,
  onBatchNumberChange,
}: DemoControlPanelProps & { webcam: ReturnType<typeof useWebcamCapture> }) {
  const [internalShipment, setInternalShipment] = useState('');
  const [internalBatch, setInternalBatch] = useState('');
  const [videoFps, setVideoFps] = useState('3');
  const shipmentNumber = controlledShipment ?? internalShipment;
  const batchNumber = controlledBatch ?? internalBatch;
  const setShipmentNumber = onShipmentNumberChange ?? setInternalShipment;
  const setBatchNumber = onBatchNumberChange ?? setInternalBatch;
  const [mode, setMode] = useState<'webcam' | 'video' | 'youtube'>('webcam');
  const [youtubeUrl, setYoutubeUrl] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);
  const demoJob = useDemoJob();

  const handleInteract = () => onUserInteract();

  return (
    <div
      className="w-full max-w-xl rounded-xl border border-slate-600 bg-slate-900/90 p-4 text-left shadow-2xl backdrop-blur"
      onClick={handleInteract}
    >
      <div className="mb-3 text-sm font-semibold uppercase tracking-[0.2em] text-cyan-300">
        Test Kontrol Paneli
      </div>

      <div className="mb-3 flex flex-wrap gap-2">
        {(['webcam', 'video', 'youtube'] as const).map((item) => (
          <button
            key={item}
            type="button"
            onClick={() => setMode(item)}
            className={`rounded-md px-3 py-2 text-sm font-medium ${
              mode === item
                ? 'bg-cyan-500 text-slate-950'
                : 'bg-slate-800 text-slate-200 hover:bg-slate-700'
            }`}
          >
            {item === 'webcam' && 'Webcam Başlat'}
            {item === 'video' && 'Video Yükle'}
            {item === 'youtube' && 'YouTube Linki'}
          </button>
        ))}
      </div>

      <div className="mb-3 grid gap-2 md:grid-cols-2">
        <input
          className="w-full rounded-md border border-slate-600 bg-slate-950 px-3 py-2 text-sm text-white"
          placeholder="Sevkiyat no (override)"
          value={shipmentNumber}
          onChange={(e) => setShipmentNumber(e.target.value)}
        />
        <input
          className="w-full rounded-md border border-slate-600 bg-slate-950 px-3 py-2 text-sm text-white"
          placeholder="Batch no (override)"
          value={batchNumber}
          onChange={(e) => setBatchNumber(e.target.value)}
        />
      </div>

      {(mode === 'video' || mode === 'youtube') && (
        <input
          className="mb-3 w-full rounded-md border border-slate-600 bg-slate-950 px-3 py-2 text-sm text-white"
          placeholder="Video FPS (varsayılan 3)"
          value={videoFps}
          onChange={(e) => setVideoFps(e.target.value)}
        />
      )}

      {mode === 'webcam' && (
        <div className="space-y-2">
          {!hideWebcamPreview && (
            <div className="overflow-hidden rounded-lg border border-slate-700 bg-black">
              <video ref={webcam.videoRef} className="h-40 w-full object-cover" muted playsInline />
              <canvas ref={webcam.canvasRef} className="hidden" />
            </div>
          )}
          {hideWebcamPreview && <canvas ref={webcam.canvasRef} className="hidden" />}
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => void webcam.start()}
              disabled={webcam.active}
              className="rounded-md bg-emerald-600 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50"
            >
              Webcam Başlat
            </button>
            <button
              type="button"
              onClick={webcam.stop}
              disabled={!webcam.active}
              className="rounded-md bg-slate-700 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50"
            >
              Durdur
            </button>
          </div>
          {webcam.lastSentAt && (
            <p className="text-xs text-slate-400">Son frame: {webcam.lastSentAt}</p>
          )}
          {webcam.error && <p className="text-xs text-red-300">{webcam.error}</p>}
        </div>
      )}

      {mode === 'video' && (
        <div className="space-y-2">
          <input
            ref={fileInputRef}
            type="file"
            accept="video/*"
            className="block w-full text-sm text-slate-300"
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) {
                void demoJob.uploadVideo(
                  file,
                  shipmentNumber || undefined,
                  batchNumber || undefined,
                  videoFps || '3',
                );
              }
            }}
          />
          {demoJob.loading && <p className="text-xs text-cyan-300">Video işleniyor...</p>}
        </div>
      )}

      {mode === 'youtube' && (
        <div className="space-y-2">
          <input
            className="w-full rounded-md border border-slate-600 bg-slate-950 px-3 py-2 text-sm text-white"
            placeholder="https://youtube.com/watch?v=..."
            value={youtubeUrl}
            onChange={(e) => setYoutubeUrl(e.target.value)}
          />
          <button
            type="button"
            disabled={!youtubeUrl || demoJob.loading}
            onClick={() =>
              void demoJob.submitYoutube(
                youtubeUrl,
                shipmentNumber || undefined,
                batchNumber || undefined,
                videoFps || '3',
              )
            }
            className="rounded-md bg-red-600 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50"
          >
            YouTube OCR Başlat
          </button>
        </div>
      )}

      {(demoJob.error || demoJob.job) && (
        <div className="mt-2">
          {demoJob.error && <p className="text-xs text-red-300">{demoJob.error}</p>}
          <JobProgress job={demoJob.job} />
        </div>
      )}

      <FormatHintBox variant="scan" />
    </div>
  );
}
