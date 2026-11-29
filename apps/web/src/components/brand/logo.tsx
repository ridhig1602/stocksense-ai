'use client';

import { useId } from 'react';
import { cn } from '@/lib/utils';

/** Canonical owner-supplied symbol. Keep wordmark typography outside this SVG. */
export function Logo({ size = 36, animated = false, className, label }: {
  size?: number; animated?: boolean; className?: string; label?: string;
}) {
  const gradientId = `stockSense-${useId().replace(/:/g, '')}`;
  return (
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 85" fill="none"
      width={size} height={size * .85} className={cn('logo-symbol', animated && 'logo-animated', className)}
      role={label ? 'img' : undefined} aria-label={label} aria-hidden={label ? undefined : true}>
      <defs><linearGradient id={gradientId} x1="0" y1="1" x2="1" y2="0">
        <stop offset="0%" stopColor="#6366F1"/><stop offset="100%" stopColor="#22D3EE"/>
      </linearGradient></defs>
      <path className="logo-path" d="M15 65 L15 38 L34 49 L49 24 L67 35 L85 10"
        stroke={`url(#${gradientId})`} strokeWidth="7" strokeLinecap="round" strokeLinejoin="round" pathLength="1"/>
      {animated && <path className="logo-travel" d="M15 65 L15 38 L34 49 L49 24 L67 35 L85 10"
        stroke="#A5F3FC" strokeWidth="7" strokeLinecap="round" strokeLinejoin="round" pathLength="1" opacity="0"/>}
      {[[15,38],[34,49],[49,24],[67,35],[85,10]].map(([cx,cy], index) => (
        <circle key={cx} className={`logo-node logo-node-${index}`} cx={cx} cy={cy} r="4" fill="#A5F3FC"/>
      ))}
      <path className="logo-baseline" d="M15 76 H85" stroke="#334155" strokeWidth="1"/>
    </svg>
  );
}

export function Brand({ size = 34, className }: { size?: number; className?: string }) {
  return <span className={cn('brand', className)}><Logo size={size}/><span className="wordmark">StockSense <b>AI</b></span></span>;
}
