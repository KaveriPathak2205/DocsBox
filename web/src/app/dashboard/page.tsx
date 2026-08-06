'use client';

import { useCallback, useEffect, useMemo, useState } from 'react';
import Image from 'next/image';
import { useRouter } from 'next/navigation';
import { ArrowRight, LogOut, Moon, Search, Star, Sun, X } from 'lucide-react';
import { Brand } from '@/components/Brand';
import { AuthGate, useAuth } from '@/lib/auth';
import { api, DocCard } from '@/lib/api';
import { useTheme } from '@/lib/theme';
import { CATEGORIES, CATEGORY_LABELS } from '@/lib/tokens';

export default function DashboardPage() {
  return (
    <AuthGate>
      <Dashboard />
    </AuthGate>
  );
}

function Dashboard() {
  const { theme, toggle } = useTheme();
  const { user, logout } = useAuth();
  const router = useRouter();
  const [docs, setDocs] = useState<DocCard[]>([]);
  const [recent, setRecent] = useState<DocCard[]>([]);
  const [favorites, setFavorites] = useState<DocCard[]>([]);
  const [favSlugs, setFavSlugs] = useState<Set<string>>(new Set());
  const [category, setCategory] = useState<string>('all');
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    const [docsRes, recentRes, favsRes, favSlugsRes] = await Promise.allSettled([
      api.listDocs(),
      api.recent(),
      api.favorites(),
      api.favoriteSlugs(),
    ]);
    if (docsRes.status === 'fulfilled') setDocs(docsRes.value);
    if (recentRes.status === 'fulfilled') setRecent(recentRes.value);
    if (favsRes.status === 'fulfilled') setFavorites(favsRes.value);
    if (favSlugsRes.status === 'fulfilled') setFavSlugs(new Set(favSlugsRes.value));
    setLoading(false);
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return docs.filter((d) => {
      const catMatch = category === 'all' || d.category === category;
      if (!catMatch) return false;
      if (!q) return true;
      return (
        d.name.toLowerCase().includes(q) ||
        d.description.toLowerCase().includes(q) ||
        d.category_label.toLowerCase().includes(q) ||
        d.tag.toLowerCase().includes(q)
      );
    });
  }, [docs, category, query]);

  const toggleFav = async (slug: string, e: React.MouseEvent) => {
    e.stopPropagation();
    const isFav = favSlugs.has(slug);
    const next = new Set(favSlugs);
    if (isFav) next.delete(slug);
    else next.add(slug);
    setFavSlugs(next);
    try {
      if (isFav) await api.removeFavorite(slug);
      else await api.addFavorite(slug);
      const [f, fs] = await Promise.all([api.favorites(), api.favoriteSlugs()]);
      setFavorites(f);
      setFavSlugs(new Set(fs));
    } catch {
      /* refresh on next load */
    }
  };

  const handleLogout = () => {
    logout();
    router.replace('/login');
  };

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[var(--db-bg)]">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-[var(--db-brand)] border-t-transparent" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[var(--db-bg)]">
      <header className="flex h-[60px] items-center justify-between border-b border-[var(--db-border)] px-6">
        <Brand size={18} />
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={toggle}
            data-testid="theme-toggle-btn"
            className="flex h-9 w-9 items-center justify-center rounded-lg border border-[var(--db-border)] bg-[var(--db-surface)]"
          >
            {theme.name === 'dark' ? (
              <Sun className="h-4 w-4 text-[var(--db-text-secondary)]" />
            ) : (
              <Moon className="h-4 w-4 text-[var(--db-text-secondary)]" />
            )}
          </button>
          <button
            type="button"
            onClick={handleLogout}
            data-testid="logout-btn"
            className="flex h-9 w-9 items-center justify-center rounded-lg border border-[var(--db-border)] bg-[var(--db-surface)]"
          >
            <LogOut className="h-4 w-4 text-[var(--db-text-secondary)]" />
          </button>
          <div className="flex h-9 w-9 items-center justify-center rounded-full border border-[var(--db-border)] bg-[var(--db-surface-hover)] font-display text-xs font-bold text-[var(--db-brand)]">
            {(user?.name || user?.email || '?').slice(0, 2).toUpperCase()}
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-5xl px-4 py-6 pb-16">
        <div className="mb-6 flex items-center gap-2 rounded-lg border border-[var(--db-border)] bg-[var(--db-surface)] px-3 py-2.5">
          <Search className="h-4 w-4 text-[var(--db-text-muted)]" />
          <input
            data-testid="dashboard-search-input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search language, framework, or API…"
            className="flex-1 bg-transparent text-sm text-[var(--db-text)] outline-none placeholder:text-[var(--db-text-muted)]"
          />
          {query && (
            <button type="button" onClick={() => setQuery('')} data-testid="clear-search-btn">
              <X className="h-4 w-4 text-[var(--db-text-muted)]" />
            </button>
          )}
        </div>

        <div className="mb-6 flex gap-2 overflow-x-auto pb-1">
          {CATEGORIES.map((c) => {
            const active = category === c;
            return (
              <button
                key={c}
                type="button"
                data-testid={`pill-${c}`}
                onClick={() => setCategory(c)}
                className={`shrink-0 rounded-full border px-3.5 py-2 text-sm ${
                  active
                    ? 'border-[var(--db-brand)] text-[var(--db-brand)]'
                    : 'border-[var(--db-border)] bg-[var(--db-surface)] text-[var(--db-text-secondary)]'
                }`}
              >
                {CATEGORY_LABELS[c]}
              </button>
            );
          })}
        </div>

        {recent.length > 0 && (
          <>
            <SectionHeader title="Continue where you left off" meta="recently viewed" />
            <div className="mb-6 flex gap-3 overflow-x-auto pb-1">
              {recent.slice(0, 8).map((d) => (
                <MiniCard
                  key={d.slug}
                  doc={d}
                  fav={favSlugs.has(d.slug)}
                  onClick={() => router.push(`/doc/${d.slug}`)}
                />
              ))}
            </div>
          </>
        )}

        {favorites.length > 0 && (
          <>
            <SectionHeader title="Your favorites" meta={`${favorites.length} saved`} />
            <div className="mb-6 flex gap-3 overflow-x-auto pb-1">
              {favorites.map((d) => (
                <MiniCard
                  key={d.slug}
                  doc={d}
                  fav
                  onClick={() => router.push(`/doc/${d.slug}`)}
                />
              ))}
            </div>
          </>
        )}

        <SectionHeader title="Browse all documentation" meta={`${filtered.length} docs`} />
        <div className="grid gap-4 sm:grid-cols-2">
          {filtered.map((d) => (
            <article
              key={d.slug}
              data-testid={`doc-card-${d.slug}`}
              onClick={() => router.push(`/doc/${d.slug}`)}
              className="relative cursor-pointer rounded-lg border border-[var(--db-border)] bg-[var(--db-surface)] p-4 pt-6 transition hover:border-[var(--db-brand)]/40"
            >
              <span
                className="absolute left-4 top-0 rounded-b px-2 py-0.5 font-mono text-[10px] font-medium tracking-wide text-[#10131c]"
                style={{ backgroundColor: d.tab_color }}
              >
                {d.tab_label}
              </span>
              <button
                type="button"
                data-testid={`fav-btn-${d.slug}`}
                onClick={(e) => toggleFav(d.slug, e)}
                className="absolute right-3 top-3"
              >
                <Star
                  className={`h-4 w-4 ${favSlugs.has(d.slug) ? 'fill-[var(--db-brand)] text-[var(--db-brand)]' : 'text-[var(--db-text-muted)] opacity-50'}`}
                />
              </button>
              <div className="mb-2 flex items-center gap-2">
                <Image src={d.logo_url} alt="" width={22} height={22} unoptimized />
                <h3 className="font-display text-base font-bold text-[var(--db-text)]">{d.name}</h3>
              </div>
              <p className="text-xs leading-relaxed text-[var(--db-text-secondary)]">{d.description}</p>
              <div className="mt-4 flex items-center justify-between">
                <span className="font-mono text-[11px] text-[var(--db-text-muted)]">{d.tag}</span>
                <ArrowRight className="h-3.5 w-3.5 text-[var(--db-text-muted)]" />
              </div>
            </article>
          ))}
        </div>

        {filtered.length === 0 && (
          <div data-testid="no-results" className="py-16 text-center">
            <Search className="mx-auto h-7 w-7 text-[var(--db-text-muted)]" />
            <p className="mt-3 text-sm text-[var(--db-text-muted)]">
              No docs match your search. Try a different keyword.
            </p>
          </div>
        )}
      </main>
    </div>
  );
}

function SectionHeader({ title, meta }: { title: string; meta: string }) {
  return (
    <div className="mb-3 flex items-baseline justify-between">
      <h2 className="font-display text-base font-bold text-[var(--db-text)]">{title}</h2>
      <span className="font-mono text-[11px] uppercase tracking-wider text-[var(--db-text-muted)]">
        {meta}
      </span>
    </div>
  );
}

function MiniCard({ doc, onClick, fav }: { doc: DocCard; onClick: () => void; fav?: boolean }) {
  return (
    <button
      type="button"
      data-testid={`mini-card-${doc.slug}`}
      onClick={onClick}
      className="min-w-[180px] rounded-lg border border-[var(--db-border)] bg-[var(--db-surface)] p-3.5 text-left"
    >
      <div className="flex items-center justify-between">
        <span className="text-sm font-semibold text-[var(--db-text)]">{doc.name}</span>
        {fav && <Star className="h-3.5 w-3.5 fill-[var(--db-brand)] text-[var(--db-brand)]" />}
      </div>
      <span className="mt-1 block font-mono text-[11px] text-[var(--db-text-muted)]">
        {doc.category_label.toLowerCase()}
      </span>
    </button>
  );
}
