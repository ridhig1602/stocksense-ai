import { Logo } from '@/components/brand/logo';
export default function Loading() { return <main className="loading-screen" aria-label="Loading workspace" role="status"><Logo size={56} animated/><p>Preparing your workspace</p><div className="skeleton-grid">{[0,1,2,3].map(i=><div className="skeleton" key={i}/>)}</div></main>; }
