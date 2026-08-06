'use client';

export function Brand({ size = 22 }: { size?: number }) {
  return (
    <div className="flex items-end" data-testid="brand-logo">
      <span
        className="font-display font-bold tracking-tight text-[var(--db-text)]"
        style={{ fontSize: size }}
      >
        Docs
      </span>
      <span
        className="ml-0.5 inline-block rotate-[-1.5deg] rounded-tl-sm rounded-tr-lg rounded-bl rounded-br-[10px] bg-[var(--db-brand)] px-1.5 font-display font-bold tracking-tight text-[var(--db-brand-ink)]"
        style={{ fontSize: size }}
      >
        Box
      </span>
    </div>
  );
}
