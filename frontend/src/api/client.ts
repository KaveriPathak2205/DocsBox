/**
 * API client for DocsBox. Reads the JWT from secure storage on every call.
 * Uses EXPO_PUBLIC_BACKEND_URL — the /api prefix is appended here.
 */
import { storage } from '@/src/utils/storage';

const BASE = process.env.EXPO_PUBLIC_BACKEND_URL;
// iOS SecureStore only allows alphanumerics, ".", "-", "_" in keys.
// A ":" throws SecureStore.setItemAsync on iOS and silently kills auth.
export const TOKEN_KEY = 'docsbox_auth_token';

type Method = 'GET' | 'POST' | 'DELETE' | 'PUT' | 'PATCH';

async function request<T>(method: Method, path: string, body?: unknown): Promise<T> {
  const token = await storage.secureGet<string>(TOKEN_KEY, '');
  const headers: Record<string, string> = { 'Content-Type': 'application/json' };
  if (token) headers.Authorization = `Bearer ${token}`;
  const res = await fetch(`${BASE}/api${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  let data: any = null;
  if (text) {
    try { data = JSON.parse(text); } catch { data = text; }
  }
  if (!res.ok) {
    const message = (data && data.detail) || `Request failed (${res.status})`;
    throw new Error(typeof message === 'string' ? message : JSON.stringify(message));
  }
  return data as T;
}

export type UserOut = { id: string; email: string; name?: string };
export type AuthResponse = { token: string; user: UserOut };
export type DocCard = {
  slug: string; name: string; category: string; category_label: string;
  tab_label: string; tab_color: string; logo_url: string; description: string; tag: string;
};
export type Section = { id: string; title: string; content: string; source_url?: string };
export type DocFull = DocCard & { source_url: string; sections: Section[] };
export type ChatSource = { section_id: string; section_title: string };
export type ChatMessage = {
  id: string; role: 'user' | 'assistant'; content: string;
  source: ChatSource | null; created_at: string;
};

export const api = {
  signup: (email: string, password: string, name?: string) =>
    request<AuthResponse>('POST', '/auth/signup', { email, password, name }),
  login: (email: string, password: string) =>
    request<AuthResponse>('POST', '/auth/login', { email, password }),
  me: () => request<UserOut>('GET', '/auth/me'),
  listDocs: () => request<DocCard[]>('GET', '/docs'),
  getDoc: (slug: string) => request<DocFull>('GET', `/docs/${slug}`),
  recent: () => request<DocCard[]>('GET', '/recent'),
  favorites: () => request<DocCard[]>('GET', '/favorites'),
  favoriteSlugs: () => request<string[]>('GET', '/favorites/slugs'),
  addFavorite: (slug: string) => request<{ ok: boolean }>('POST', '/favorites', { slug }),
  removeFavorite: (slug: string) => request<{ ok: boolean }>('DELETE', `/favorites/${slug}`),
  chatHistory: (slug: string, sessionId: string) =>
    request<{ messages: ChatMessage[] }>('GET', `/docs/${slug}/chat?session_id=${encodeURIComponent(sessionId)}`),
  sendChat: (slug: string, sessionId: string, message: string) =>
    request<ChatMessage>('POST', `/docs/${slug}/chat`, { session_id: sessionId, message }),
};
