export type PanelStatus = 'idle' | 'match' | 'mismatch';

export interface LoadMismatchAlert {
  scannedLoadId: string;
  shipmentNumber: string;
  productCode: string;
  message: string;
  timestamp: string;
}

export interface LoadMatchApproved {
  scannedLoadId: string;
  shipmentNumber: string;
  productCode: string;
  message: string;
  timestamp: string;
}

export interface PanelEvent {
  status: PanelStatus;
  shipmentNumber?: string;
  productCode?: string;
  message?: string;
}
