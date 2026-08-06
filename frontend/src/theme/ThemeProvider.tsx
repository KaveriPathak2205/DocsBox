import React, { createContext, useContext, useEffect, useMemo, useState, useCallback } from 'react';
import { storage } from '@/src/utils/storage';
import { DARK, LIGHT, ThemeName, ThemeTokens } from './tokens';

type Ctx = { theme: ThemeTokens; toggle: () => void; setTheme: (t: ThemeName) => void };
const ThemeCtx = createContext<Ctx>({ theme: DARK, toggle: () => {}, setTheme: () => {} });
const KEY = 'docsbox:theme';

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [name, setName] = useState<ThemeName>('dark');

  useEffect(() => {
    (async () => {
      const saved = await storage.getItem<string>(KEY, 'dark');
      if (saved === 'light' || saved === 'dark') setName(saved);
    })();
  }, []);

  const setTheme = useCallback((t: ThemeName) => {
    setName(t);
    storage.setItem(KEY, t);
  }, []);

  const toggle = useCallback(() => {
    setName(prev => {
      const next: ThemeName = prev === 'dark' ? 'light' : 'dark';
      storage.setItem(KEY, next);
      return next;
    });
  }, []);

  const value = useMemo(
    () => ({ theme: name === 'dark' ? DARK : LIGHT, toggle, setTheme }),
    [name, toggle, setTheme],
  );
  return <ThemeCtx.Provider value={value}>{children}</ThemeCtx.Provider>;
}

export const useTheme = () => useContext(ThemeCtx);
