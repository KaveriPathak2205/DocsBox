'use client';

import { forwardRef, useCallback, useEffect, useRef, useState } from 'react';
import Image from 'next/image';
import Link from 'next/link';
import { useParams, useRouter } from 'next/navigation';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import {
  ArrowLeft,
  ArrowUpRight,
  Check,
  Copy,
  ExternalLink,
  MessageSquare,
  PanelRightClose,
  PanelRightOpen,
  Send,
} from 'lucide-react';
import { AuthGate } from '@/lib/auth';
import { api, ChatMessage, DocFull, Section } from '@/lib/api';

export default function DocPage() {
  return (
    <AuthGate>
      <DocViewer />
    </AuthGate>
  );
}

function DocViewer() {
  const params = useParams<{ slug: string }>();
  const slug = String(params.slug);
  const router = useRouter();
  const [doc, setDoc] = useState<DocFull | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [chatOpen, setChatOpen] = useState(true);
  const [highlightId, setHighlightId] = useState<string | null>(null);
  const sectionRefs = useRef<Record<string, HTMLDivElement | null>>({});

  useEffect(() => {
    setLoading(true);
    api
      .getDoc(slug)
      .then(setDoc)
      .catch((e) => setError(e instanceof Error ? e.message : 'Failed to load doc'))
      .finally(() => setLoading(false));
  }, [slug]);

  const scrollToSection = useCallback((id: string) => {
    const el = sectionRefs.current[id];
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
      setHighlightId(id);
      setTimeout(() => setHighlightId(null), 1400);
    }
  }, []);

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-[var(--db-bg)]">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-[var(--db-brand)] border-t-transparent" />
      </div>
    );
  }

  if (error || !doc) {
    return (
      <div className="flex min-h-screen flex-col items-center justify-center bg-[var(--db-bg)] px-6">
        <p className="text-[var(--db-text-secondary)]">{error ?? 'Doc not found'}</p>
        <button
          type="button"
          data-testid="back-to-dashboard-btn"
          onClick={() => router.push('/dashboard')}
          className="mt-4 rounded-lg bg-[var(--db-brand)] px-4 py-2 font-semibold text-[var(--db-brand-ink)]"
        >
          Back
        </button>
      </div>
    );
  }

  return (
    <div className="flex h-screen flex-col bg-[var(--db-bg)]">
      <header className="flex h-14 shrink-0 items-center gap-3 border-b border-[var(--db-border)] px-4">
        <button
          type="button"
          data-testid="back-btn"
          onClick={() => router.push('/dashboard')}
          className="flex h-9 w-9 items-center justify-center rounded-lg border border-[var(--db-border)] bg-[var(--db-surface)]"
        >
          <ArrowLeft className="h-4 w-4 text-[var(--db-text-secondary)]" />
        </button>
        <div className="flex min-w-0 flex-1 items-center gap-2">
          <Image src={doc.logo_url} alt="" width={18} height={18} unoptimized />
          <span className="truncate text-sm text-[var(--db-text-muted)]">{doc.category_label} /</span>
          <span className="truncate text-sm font-semibold text-[var(--db-text)]">{doc.name}</span>
        </div>
        <button
          type="button"
          data-testid="chat-toggle-btn"
          onClick={() => setChatOpen((v) => !v)}
          className="flex h-9 w-9 items-center justify-center rounded-lg border border-[var(--db-border)] bg-[var(--db-surface)]"
        >
          {chatOpen ? (
            <PanelRightClose className="h-4 w-4 text-[var(--db-text-secondary)]" />
          ) : (
            <PanelRightOpen className="h-4 w-4 text-[var(--db-text-secondary)]" />
          )}
        </button>
      </header>

      <div className="flex min-h-0 flex-1">
        <aside className="hidden w-56 shrink-0 overflow-y-auto border-r border-[var(--db-border)] p-4 lg:block">
          <p className="mb-3 font-mono text-[11px] uppercase tracking-wider text-[var(--db-text-muted)]">
            On this page
          </p>
          <nav className="space-y-1">
            {doc.sections.map((s) => (
              <button
                key={s.id}
                type="button"
                data-testid={`toc-item-${s.id}`}
                onClick={() => scrollToSection(s.id)}
                className="block w-full rounded px-2 py-2 text-left text-sm text-[var(--db-text-secondary)] hover:bg-[var(--db-surface)] hover:text-[var(--db-text)]"
              >
                {s.title}
              </button>
            ))}
          </nav>
        </aside>

        <main className="min-w-0 flex-1 overflow-y-auto px-6 py-6 lg:px-10">
          <p className="font-mono text-xs text-[var(--db-link)]">
            {doc.source_url.replace(/^https?:\/\//, '').split('/')[0]}
          </p>
          <h1 className="mt-1 font-display text-3xl font-bold tracking-tight text-[var(--db-text)]">
            {doc.name}
          </h1>
          <div className="mt-3 flex gap-2">
            <span className="rounded-full border border-[var(--db-border)] px-2.5 py-1 font-mono text-[11px] text-[var(--db-text-secondary)]">
              {doc.tag}
            </span>
            <span className="rounded-full border border-[var(--db-border)] px-2.5 py-1 font-mono text-[11px] text-[var(--db-text-secondary)]">
              {doc.category_label}
            </span>
          </div>

          {doc.sections.map((section) => (
            <SectionBlock
              key={section.id}
              section={section}
              highlighted={highlightId === section.id}
              ref={(el) => {
                sectionRefs.current[section.id] = el;
              }}
            />
          ))}
        </main>

        {chatOpen && (
          <aside
            data-testid="chat-panel"
            className="flex w-full shrink-0 flex-col border-l border-[var(--db-border)] bg-[var(--db-surface)] sm:w-96"
          >
            <ChatPanel slug={doc.slug} docName={doc.name} docTag={doc.tag} onJump={scrollToSection} />
          </aside>
        )}
      </div>
    </div>
  );
}

const SectionBlock = forwardRef<
  HTMLDivElement,
  { section: Section; highlighted: boolean }
>(function SectionBlock({ section, highlighted }, ref) {
  return (
    <div
      ref={ref}
      id={section.id}
      data-testid={`section-block-${section.id}`}
      className={`mb-8 scroll-mt-4 rounded-md py-2 ${highlighted ? 'flash-highlight border-l-[3px] border-[var(--db-brand)] pl-3' : ''}`}
    >
      <h2 className="font-display text-xl font-bold text-[var(--db-text)]">{section.title}</h2>
      <div className="prose-doc mt-2">
        <ReactMarkdown
          remarkPlugins={[remarkGfm]}
          components={{
            code({ className, children, ...props }) {
              const text = String(children).replace(/\n$/, '');
              const isBlock = className?.includes('language-') || text.includes('\n');
              if (isBlock) return <CodeBlock code={text} />;
              return (
                <code {...props} className={className}>
                  {children}
                </code>
              );
            },
            pre({ children }) {
              return <>{children}</>;
            },
          }}
        >
          {section.content}
        </ReactMarkdown>
      </div>
      {section.source_url && (
        <Link
          href={section.source_url}
          target="_blank"
          data-testid={`section-source-${section.id}`}
          className="mt-2 inline-flex items-center gap-1 rounded-full border border-[var(--db-border)] px-2.5 py-1 font-mono text-[11px] text-[var(--db-text-muted)] hover:text-[var(--db-text)]"
        >
          <ExternalLink className="h-3 w-3" />
          {section.source_url.replace(/^https?:\/\//, '')}
        </Link>
      )}
    </div>
  );
});

function CodeBlock({ code }: { code: string }) {
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    await navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 1400);
  };
  return (
    <div className="group relative my-3 rounded-lg border border-[var(--db-border)] bg-[var(--db-code-bg)] p-4">
      <button
        type="button"
        data-testid="copy-code-btn"
        onClick={copy}
        className="absolute right-2 top-2 flex items-center gap-1 rounded border border-[var(--db-border)] px-2 py-1 opacity-0 transition group-hover:opacity-100"
      >
        {copied ? (
          <Check className="h-3 w-3 text-[var(--db-brand)]" />
        ) : (
          <Copy className="h-3 w-3 text-[var(--db-text-muted)]" />
        )}
        <span className="font-mono text-[10px] text-[var(--db-text-muted)]">
          {copied ? 'copied' : 'copy'}
        </span>
      </button>
      <pre>
        <code className="font-mono text-[12.5px] leading-5 text-[var(--db-code-text)]">{code}</code>
      </pre>
    </div>
  );
}

function ChatPanel({
  slug,
  docName,
  docTag,
  onJump,
}: {
  slug: string;
  docName: string;
  docTag: string;
  onJump: (sectionId: string) => void;
}) {
  const [sessionId] = useState(() => `sess-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  const send = async () => {
    const text = input.trim();
    if (!text || sending) return;
    setSending(true);
    const localUser: ChatMessage = {
      id: `local-${Date.now()}`,
      role: 'user',
      content: text,
      source: null,
      created_at: new Date().toISOString(),
    };
    setMessages((m) => [...m, localUser]);
    setInput('');
    try {
      const aiMsg = await api.sendChat(slug, sessionId, text);
      setMessages((m) => [...m, aiMsg]);
    } catch (e) {
      setMessages((m) => [
        ...m,
        {
          id: `err-${Date.now()}`,
          role: 'assistant',
          content: `Sorry — ${e instanceof Error ? e.message : 'the AI is unreachable right now.'}`,
          source: null,
          created_at: new Date().toISOString(),
        },
      ]);
    } finally {
      setSending(false);
      setTimeout(() => bottomRef.current?.scrollIntoView({ behavior: 'smooth' }), 50);
    }
  };

  return (
    <>
      <div className="flex items-center gap-2 border-b border-[var(--db-border)] px-4 py-3">
        <span className="h-2 w-2 rounded-full bg-[#7fd4a8]" />
        <div>
          <p className="text-sm font-semibold text-[var(--db-text)]">Ask about this doc</p>
          <p className="font-mono text-[11px] text-[var(--db-text-muted)]">
            Scoped to {docName} · {docTag}
          </p>
        </div>
      </div>

      <div className="flex-1 space-y-3 overflow-y-auto p-4">
        {messages.length === 0 && (
          <div className="py-12 text-center">
            <MessageSquare className="mx-auto h-6 w-6 text-[var(--db-text-muted)]" />
            <p className="mt-2 text-xs leading-relaxed text-[var(--db-text-muted)]">
              Ask any question about {docName}.
              <br />
              Answers come only from this doc&apos;s excerpts.
            </p>
          </div>
        )}
        {messages.map((item) => (
          <div
            key={item.id}
            data-testid={`chat-msg-${item.role}`}
            className={`max-w-[92%] rounded-xl border px-3 py-2.5 text-sm leading-relaxed ${
              item.role === 'user'
                ? 'ml-auto border-[var(--db-border)] bg-[var(--db-surface-raised)] text-[var(--db-text)]'
                : 'border-[var(--db-border-soft)] bg-[var(--db-bg)] text-[var(--db-text)]'
            }`}
          >
            {item.content}
            {item.role === 'assistant' && item.source && (
              <button
                type="button"
                data-testid={`jump-to-source-${item.source.section_id}`}
                onClick={() => onJump(item.source!.section_id)}
                className="mt-2 inline-flex items-center gap-1 rounded-full border border-[var(--db-brand)] px-2.5 py-1 text-xs font-semibold text-[var(--db-brand)]"
              >
                <ArrowUpRight className="h-3 w-3" />
                Jump to {item.source.section_title}
              </button>
            )}
          </div>
        ))}
        <div ref={bottomRef} />
      </div>

      <div className="flex gap-2 border-t border-[var(--db-border)] p-3">
        <input
          data-testid="chat-input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && send()}
          placeholder="Ask a question about this doc…"
          className="flex-1 rounded-lg border border-[var(--db-border)] bg-[var(--db-surface-raised)] px-3 py-2.5 text-sm text-[var(--db-text)] outline-none placeholder:text-[var(--db-text-muted)]"
        />
        <button
          type="button"
          data-testid="chat-send-btn"
          onClick={send}
          disabled={sending}
          className="flex h-11 w-11 items-center justify-center rounded-lg bg-[var(--db-brand)] disabled:opacity-70"
        >
          {sending ? (
            <div className="h-4 w-4 animate-spin rounded-full border-2 border-[var(--db-brand-ink)] border-t-transparent" />
          ) : (
            <Send className="h-4 w-4 text-[var(--db-brand-ink)]" />
          )}
        </button>
      </div>
    </>
  );
}
