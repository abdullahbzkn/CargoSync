import { useOutletContext } from 'react-router-dom';
import type { AppLayoutContext } from '../layouts/AppLayout';

export function useAppLayout() {
  return useOutletContext<AppLayoutContext>();
}
