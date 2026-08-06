export type ThemeName = 'dark' | 'light';

export const CATEGORY_LABELS: Record<string, string> = {
  all: 'All',
  lang: 'Languages',
  frame: 'Frameworks',
  db: 'Databases',
  cloud: 'Cloud & DevOps',
  api: 'APIs & Protocols',
  tool: 'Tools',
};

export const CATEGORIES = ['all', 'lang', 'frame', 'db', 'cloud', 'api', 'tool'] as const;

export type ThemeTokens = {
  name: ThemeName;
  bg: string;
  surface: string;
  surfaceRaised: string;
  surfaceHover: string;
  border: string;
  borderSoft: string;
  text: string;
  textSecondary: string;
  textMuted: string;
  brand: string;
  brandInk: string;
  highlight: string;
  danger: string;
  codeBg: string;
  codeText: string;
  link: string;
};

export const DARK: ThemeTokens = {
  name: 'dark',
  bg: '#10131c',
  surface: '#171b27',
  surfaceRaised: '#1e2333',
  surfaceHover: '#252b3d',
  border: '#2a3040',
  borderSoft: '#20263380',
  text: '#edeff7',
  textSecondary: '#98a0b8',
  textMuted: '#6b7290',
  brand: '#ffcb3c',
  brandInk: '#241c04',
  highlight: 'rgba(255,203,60,0.18)',
  danger: '#ef4444',
  codeBg: '#0c0e15',
  codeText: '#c3c9dc',
  link: '#6bb6ff',
};

export const LIGHT: ThemeTokens = {
  name: 'light',
  bg: '#fbfaf6',
  surface: '#ffffff',
  surfaceRaised: '#ffffff',
  surfaceHover: '#f2efe6',
  border: '#e3e0d5',
  borderSoft: '#eeece2',
  text: '#161821',
  textSecondary: '#4a5063',
  textMuted: '#7c8299',
  brand: '#ffcb3c',
  brandInk: '#241c04',
  highlight: 'rgba(255,203,60,0.35)',
  danger: '#dc2626',
  codeBg: '#1a1d29',
  codeText: '#e6e8f0',
  link: '#2563eb',
};
