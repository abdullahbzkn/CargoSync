import { Outlet } from 'react-router-dom';
import { useLoadVerificationHub } from '../hooks/useLoadVerificationHub';
import { usePanelAudio } from '../hooks/usePanelAudio';
import { Sidebar } from './Sidebar';

export function AppLayout() {
  const { connectionState, panelEvent } = useLoadVerificationHub();
  const { muted, setMuted, unlock } = usePanelAudio(panelEvent.status);

  return (
    <div className="flex min-h-screen bg-slate-950 text-slate-100">
      <Sidebar />
      <div className="flex min-h-screen flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-slate-700 bg-slate-900/80 px-6 py-3">
          <p className="text-sm text-slate-400">Operatör Dashboard</p>
          <div className="flex items-center gap-3 text-sm">
            <span className="rounded-full border border-slate-600 px-3 py-1 font-mono text-cyan-300">
              SignalR: {connectionState}
            </span>
            <button
              type="button"
              onClick={() => {
                unlock();
                setMuted((value) => !value);
              }}
              className="rounded-md bg-slate-800 px-3 py-1 font-medium text-white hover:bg-slate-700"
            >
              {muted ? 'Sesi Aç' : 'Sessiz'}
            </button>
          </div>
        </header>
        <Outlet
          context={{
            panelEvent,
            connectionState,
            muted,
            unlock,
          }}
        />
      </div>
    </div>
  );
}

export interface AppLayoutContext {
  panelEvent: ReturnType<typeof useLoadVerificationHub>['panelEvent'];
  connectionState: string;
  muted: boolean;
  unlock: () => void;
}
