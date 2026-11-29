'use client';
import { useEffect, useState } from 'react';
import { Moon, Sun } from 'lucide-react';
import { Button } from './ui/button';

export function ThemeToggle({ defaultTheme = 'light' }: { defaultTheme?: 'light'|'dark' }) {
  const [theme, setTheme] = useState(defaultTheme);
  useEffect(() => {
    let initial = defaultTheme;
    try { const saved = localStorage.getItem('stocksense-theme'); if (saved === 'dark' || saved === 'light') initial = saved; } catch {}
    setTheme(initial);
    document.documentElement.dataset.theme = initial;
  }, [defaultTheme]);
  function toggle() {
    const next = theme === 'dark' ? 'light' : 'dark';
    setTheme(next); document.documentElement.dataset.theme = next;
    try { localStorage.setItem('stocksense-theme', next); } catch {}
  }
  return <Button variant="ghost" className="theme-toggle" aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`} onClick={toggle}>
    {theme === 'dark' ? <Sun size={17}/> : <Moon size={17}/>}
  </Button>;
}
