import { useCallback, useEffect, useRef, useState } from 'react';
import type { PanelStatus } from '../types/alerts';

function playTone(frequency: number, durationMs: number) {
  const context = new AudioContext();
  const oscillator = context.createOscillator();
  const gain = context.createGain();
  oscillator.type = 'sine';
  oscillator.frequency.value = frequency;
  oscillator.connect(gain);
  gain.connect(context.destination);
  gain.gain.setValueAtTime(0.15, context.currentTime);
  oscillator.start();
  oscillator.stop(context.currentTime + durationMs / 1000);
  window.setTimeout(() => void context.close(), durationMs + 100);
}

export function usePanelAudio(status: PanelStatus) {
  const [muted, setMuted] = useState(false);
  const previousStatus = useRef<PanelStatus>('idle');
  const unlocked = useRef(false);

  const unlock = useCallback(() => {
    unlocked.current = true;
  }, []);

  useEffect(() => {
    if (muted || !unlocked.current) return;
    if (status === previousStatus.current) return;

    const play = async (basename: string, fallbackHz: number) => {
      for (const src of [`/${basename}.mp3`, `/${basename}.wav`]) {
        try {
          const audio = new Audio(src);
          audio.volume = 0.8;
          await audio.play();
          return;
        } catch {
          // try next source
        }
      }
      playTone(fallbackHz, status === 'mismatch' ? 500 : 250);
    };

    if (status === 'match') {
      void play('success', 880);
    } else if (status === 'mismatch') {
      void play('error', 220);
    }

    previousStatus.current = status;
  }, [muted, status]);

  return { muted, setMuted, unlock };
}
