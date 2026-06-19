import { useEffect, useRef, useState } from 'react';
import * as signalR from '@microsoft/signalr';
import type { LoadMatchApproved, LoadMismatchAlert, PanelEvent, PanelStatus } from '../types/alerts';

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:5095';
const RESET_MS = 5000;

export function useLoadVerificationHub() {
  const [connectionState, setConnectionState] = useState<string>('Bağlanıyor...');
  const [panelEvent, setPanelEvent] = useState<PanelEvent>({ status: 'idle' });
  const resetTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  const showEvent = (status: PanelStatus, payload: { shipmentNumber: string; productCode: string; message: string }) => {
    if (resetTimer.current) {
      clearTimeout(resetTimer.current);
    }

    setPanelEvent({
      status,
      shipmentNumber: payload.shipmentNumber,
      productCode: payload.productCode,
      message: payload.message,
    });

    resetTimer.current = setTimeout(() => {
      setPanelEvent({ status: 'idle' });
    }, RESET_MS);
  };

  useEffect(() => {
    const connection = new signalR.HubConnectionBuilder()
      .withUrl(`${API_URL}/hubs/load-verification`)
      .withAutomaticReconnect()
      .build();

    connection.on('LoadMismatchAlert', (alert: LoadMismatchAlert) => {
      showEvent('mismatch', {
        shipmentNumber: alert.shipmentNumber,
        productCode: alert.productCode,
        message: alert.message,
      });
    });

    connection.on('LoadMatchApproved', (approval: LoadMatchApproved) => {
      showEvent('match', {
        shipmentNumber: approval.shipmentNumber,
        productCode: approval.productCode,
        message: approval.message,
      });
    });

    connection.onreconnecting(() => setConnectionState('Yeniden bağlanıyor...'));
    connection.onreconnected(() => setConnectionState('Bağlandı'));
    connection.onclose(() => setConnectionState('Bağlantı kesildi'));

    connection
      .start()
      .then(() => setConnectionState('Bağlandı'))
      .catch(() => setConnectionState('Bağlantı hatası'));

    return () => {
      if (resetTimer.current) {
        clearTimeout(resetTimer.current);
      }
      connection.stop();
    };
  }, []);

  return { connectionState, panelEvent };
}
