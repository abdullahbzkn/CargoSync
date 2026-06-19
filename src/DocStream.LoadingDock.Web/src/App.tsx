import { Navigate, Route, Routes } from 'react-router-dom';
import { AppLayout } from './layouts/AppLayout';
import { ExpectedLoadsPage } from './pages/ExpectedLoadsPage';
import { HistoryPage } from './pages/HistoryPage';
import { LiveScanPage } from './pages/LiveScanPage';

export function App() {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<Navigate to="/live" replace />} />
        <Route path="live" element={<LiveScanPage />} />
        <Route path="expected-loads" element={<ExpectedLoadsPage />} />
        <Route path="history" element={<HistoryPage />} />
      </Route>
    </Routes>
  );
}
