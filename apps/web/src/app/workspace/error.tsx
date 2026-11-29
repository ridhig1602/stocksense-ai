'use client';
import { Logo } from '@/components/brand/logo';
import { Button } from '@/components/ui/button';
export default function Error({reset}:{reset:()=>void}) { return <main className="loading-screen"><Logo size={56}/><h1>Let’s try that again.</h1><p>The workspace could not load. Your local data has not been changed.</p><Button onClick={reset}>Retry workspace</Button><a className="text-link" href="/">Return to home</a></main>; }
