'use client';

import { FormEvent, useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { Moon, Sun } from 'lucide-react';
import { Brand } from '@/components/Brand';
import { GuestGate, useAuth } from '@/lib/auth';
import { useTheme } from '@/lib/theme';

export default function LoginPage() {
  return (
    <GuestGate>
      <LoginForm />
    </GuestGate>
  );
}

function LoginForm() {
  const { login } = useAuth();
  const { theme, toggle } = useTheme();
  const router = useRouter();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    if (!email.trim() || !password) {
      setError('Enter your email and password.');
      return;
    }
    setError(null);
    setBusy(true);
    try {
      await login(email.trim(), password);
      router.replace('/dashboard');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="min-h-screen bg-[var(--db-bg)]">
      <div className="mx-auto flex max-w-lg items-center justify-between px-6 py-4">
        <Brand size={22} />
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
      </div>

      <form onSubmit={submit} className="mx-auto max-w-lg px-6 pb-12 pt-8">
        <h1 className="font-display text-3xl font-bold tracking-tight text-[var(--db-text)]">
          Welcome back
        </h1>
        <p className="mt-2 text-sm text-[var(--db-text-secondary)]">
          Log in to keep browsing your docs.
        </p>

        <label className="mt-8 block">
          <span className="mb-1.5 block text-sm font-medium text-[var(--db-text-secondary)]">
            Email
          </span>
          <input
            data-testid="login-email-input"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="you@company.com"
            className="w-full rounded-lg border border-[var(--db-border)] bg-[var(--db-surface)] px-3.5 py-3 text-[var(--db-text)] outline-none focus:border-[var(--db-brand)]"
          />
        </label>

        <label className="mt-4 block">
          <span className="mb-1.5 block text-sm font-medium text-[var(--db-text-secondary)]">
            Password
          </span>
          <input
            data-testid="login-password-input"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="••••••••"
            className="w-full rounded-lg border border-[var(--db-border)] bg-[var(--db-surface)] px-3.5 py-3 text-[var(--db-text)] outline-none focus:border-[var(--db-brand)]"
          />
        </label>

        {error && (
          <p data-testid="login-error-text" className="mt-3 text-sm font-medium text-[var(--db-danger)]">
            {error}
          </p>
        )}

        <button
          data-testid="login-submit-button"
          type="submit"
          disabled={busy}
          className="mt-6 w-full rounded-lg bg-[var(--db-brand)] py-3.5 font-semibold text-[var(--db-brand-ink)] disabled:opacity-70"
        >
          {busy ? 'Logging in…' : 'Log in'}
        </button>

        <p className="mt-6 text-center text-sm text-[var(--db-text-secondary)]">
          Don&apos;t have an account?{' '}
          <Link href="/signup" data-testid="go-to-signup-link" className="font-semibold text-[var(--db-brand)]">
            Sign up
          </Link>
        </p>
      </form>
    </div>
  );
}
