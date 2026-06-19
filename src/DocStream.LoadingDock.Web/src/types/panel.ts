export interface ScannedLoadSummary {
  id: string;
  shipmentNumber: string;
  productCode: string;
  batchNumber: string;
  quantity?: number;
  cameraId: string;
  capturedAt: string;
  matchResult: string;
  message: string;
}

export interface EdgeMetrics {
  ocrEngine: string;
  ocrLastDurationMs: number;
  ocrTotalCount: number;
  ocrLowConfidenceCount: number;
  queueDepth: number;
  failedQueueDepth: number;
  reviewQueueDepth: number;
  rtspConnected: boolean;
  rtspFramesProcessed: number;
  rtspFramesSkipped: number;
  rtspReconnectCount: number;
  lastError?: string | null;
  lastErrorAt?: string | null;
}

export interface ReviewQueueItem {
  id: string;
  parsed: {
    shipmentNumber: string;
    productCode: string;
    batchNumber: string;
    quantity: number;
    cameraId: string;
    rawOcrText: string;
  };
  rawOcrText: string;
  confidence: number;
  source: string;
  createdAt: string;
}

export interface DemoJob {
  jobId: string;
  type: 'video' | 'youtube';
  status: 'pending' | 'running' | 'completed' | 'failed';
  createdAt: string;
  framesProcessed: number;
  totalFrames: number;
  progress: number;
  results: Array<Record<string, unknown>>;
  error?: string | null;
}

export interface ExpectedLoadItem {
  id: string;
  shipmentNumber: string;
  productCode: string;
  batchNumber: string;
  quantity: number;
  createdAt: string;
  status: string;
}

export interface CreateExpectedLoadPayload {
  shipmentNumber: string;
  productCode: string;
  batchNumber: string;
  quantity: number;
}

export interface ScannedLoadHistoryItem {
  id: string;
  shipmentNumber: string;
  productCode: string;
  batchNumber: string;
  quantity?: number;
  cameraId: string;
  capturedAt: string;
  matchResult: string;
  message: string;
  matchedExpectedLoadId?: string | null;
}
