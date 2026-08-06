'use client';

import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { DARK, LIGHT, ThemeName, ThemeTokens } from './tokens';

type Ctx = { theme: ThemeTokens; toggle: () => void };
const ThemeCtx = createContext<Ctx>({ theme: DARK, toggle: () => {} });
const KEY = 'docsbox_theme';

function applyThemeVars(t: ThemeTokens) {
  const root = document.documentElement;
  root.style.setProperty('--db-bg', t.bg);
  root.style.setProperty('--db-surface', t.surface);
  root.style.setProperty('--db-surface-raised', t.surfaceRaised);
  root.style.setProperty('--db-surface-hover', t.surfaceHover);
  root.style.setProperty('--db-border', t.border);
  root.style.setProperty('--db-border-soft', t.borderSoft);
  root.style.setProperty('--db-text', t.text);
  root.style.setProperty('--db-text-secondary', t.textSecondary);
  root.style.setProperty('--db-text-muted', t.textMuted);
  root.style.setProperty('--db-brand', t.brand);
  root.style.setProperty('--db-brand-ink', t.brandInk);
  root.style.setProperty('--db-highlight', t.highlight);
  root.style.setProperty('--db-danger', t.danger);
  root.style.setProperty('--db-code-bg', t.codeBg);
  root.style.setProperty('--db-code-text', t.codeText);
  root.style.setProperty('--db-link', t.link);
}

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [name, setName] = useState<ThemeName>('dark');

  useEffect(() => {
    const saved = localStorage.getItem(KEY);
    if (saved === 'light' || saved === 'dark') setName(saved);
  }, []);

  const theme = name === 'dark' ? DARK : LIGHT;

  useEffect(() => {
    applyThemeVars(theme);
  }, [theme]);

  const toggle = useCallback(() => {
    setName((prev) => {
      const next: ThemeName = prev === 'dark' ? 'light' : 'dark';
      localStorage.setItem(KEY, next);
      return next;
    });
  }, []);

  const value = useMemo(() => ({ theme, toggle }), [theme, toggle]);

  return <ThemeCtx.Provider value={value}>{children}</ThemeCtx.Provider>;
}

export const useTheme = () => useContext(ThemeCtx);
