'use client';

import { FormEvent, useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { Moon, Sun } from 'lucide-react';
import { Brand } from '@/components/Brand';
import { GuestGate, useAuth } from '@/lib/auth';
import { useTheme } from '@/lib/theme';

export default function SignupPage() {
  return (
    <GuestGate>
      <SignupForm />
    </GuestGate>
  );
}

function SignupForm() {
  const { signup } = useAuth();
  const { theme, toggle } = useTheme();
  const router = useRouter();
  const [name, setName] = useState('');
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
    if (password.length < 6) {
      setError('Password must be at least 6 characters.');
      return;
    }
    setError(null);
    setBusy(true);
    try {
      await signup(email.trim(), password, name.trim() || undefined);
      router.replace('/dashboard');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Sign up failed');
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

      <form onSubmit={submit} className="mx-auto max-w-lg px-6 pb-12 pt-6">
        <h1 className="font-display text-3xl font-bold tracking-tight text-[var(--db-text)]">
          Create your account
        </h1>
        <p className="mt-2 text-sm text-[var(--db-text-secondary)]">
          Free to start. No credit card needed.
        </p>

        <label className="mt-8 block">
          <span className="mb-1.5 block text-sm font-medium text-[var(--db-text-secondary)]">Name</span>
          <input
            data-testid="signup-name-input"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Ada Lovelace"
            className="w-full rounded-lg border border-[var(--db-border)] bg-[var(--db-surface)] px-3.5 py-3 text-[var(--db-text)] outline-none focus:border-[var(--db-brand)]"
          />
        </label>

        <label className="mt-4 block">
          <span className="mb-1.5 block text-sm font-medium text-[var(--db-text-secondary)]">Email</span>
          <input
            data-testid="signup-email-input"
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
            data-testid="signup-password-input"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="At least 6 characters"
            className="w-full rounded-lg border border-[var(--db-border)] bg-[var(--db-surface)] px-3.5 py-3 text-[var(--db-text)] outline-none focus:border-[var(--db-brand)]"
          />
        </label>

        {error && (
          <p data-testid="signup-error-text" className="mt-3 text-sm font-medium text-[var(--db-danger)]">
            {error}
          </p>
        )}

        <button
          data-testid="signup-submit-button"
          type="submit"
          disabled={busy}
          className="mt-6 w-full rounded-lg bg-[var(--db-brand)] py-3.5 font-semibold text-[var(--db-brand-ink)] disabled:opacity-70"
        >
          {busy ? 'Creating account…' : 'Create account'}
        </button>

        <p className="mt-6 text-center text-sm text-[var(--db-text-secondary)]">
          Already have an account?{' '}
          <Link href="/login" data-testid="go-to-login-link" className="font-semibold text-[var(--db-brand)]">
            Log in
          </Link>
        </p>
      </form>
    </div>
  );
}
