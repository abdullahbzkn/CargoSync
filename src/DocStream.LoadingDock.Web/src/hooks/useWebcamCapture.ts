import { useCallback, useEffect, useRef, useState } from 'react';

const EDGE_URL = import.meta.env.VITE_EDGE_URL ?? 'http://localhost:8000';

export interface WebcamCaptureOptions {
  getShipmentNumber?: () => string | undefined;
  getBatchNumber?: () => string | undefined;
}

export function useWebcamCapture(intervalMs = 1000, options?: WebcamCaptureOptions) {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const getShipmentNumberRef = useRef(options?.getShipmentNumber);
  const getBatchNumberRef = useRef(options?.getBatchNumber);
  const [active, setActive] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [lastSentAt, setLastSentAt] = useState<string | null>(null);

  getShipmentNumberRef.current = options?.getShipmentNumber;
  getBatchNumberRef.current = options?.getBatchNumber;

  const stop = useCallback(() => {
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;
    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
    setActive(false);
  }, []);

  const start = useCallback(async () => {
    setError(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'environment' },
        audio: false,
      });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        await videoRef.current.play();
      }
      setActive(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Webcam permission denied');
      stop();
    }
  }, [stop]);

  useEffect(() => {
    if (!active) return;

    const timer = window.setInterval(async () => {
      const video = videoRef.current;
      const canvas = canvasRef.current;
      if (!video || !canvas || video.readyState < 2) return;

      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      const ctx = canvas.getContext('2d');
      if (!ctx) return;
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

      const blob = await new Promise<Blob | null>((resolve) =>
        canvas.toBlob(resolve, 'image/jpeg', 0.85),
      );
      if (!blob) return;

      const form = new FormData();
      form.append('file', blob, 'webcam-frame.jpg');
      form.append('source', 'webcam');
      form.append('camera_id', 'CAM-WEB-BROWSER');

      const shipmentNumber = getShipmentNumberRef.current?.()?.trim();
      if (shipmentNumber) {
        form.append('shipment_number', shipmentNumber);
      }

      const batchNumber = getBatchNumberRef.current?.()?.trim();
      if (batchNumber) {
        form.append('batch_number', batchNumber);
      }

      try {
        await fetch(`${EDGE_URL}/ocr/pallet`, { method: 'POST', body: form });
        setLastSentAt(new Date().toLocaleTimeString());
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Frame send failed');
      }
    }, intervalMs);

    return () => window.clearInterval(timer);
  }, [active, intervalMs]);

  useEffect(() => () => stop(), [stop]);

  return { videoRef, canvasRef, active, error, lastSentAt, start, stop };
}
