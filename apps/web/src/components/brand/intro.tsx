'use client';
import { useEffect, useRef, useState } from 'react';
import { Logo } from './logo';

export function BrandIntro() {
  const [visible, setVisible] = useState(false);
  // Retain the eligibility decision across Strict Mode effect setup/cleanup.
  const eligible = useRef<boolean | null>(null);
  useEffect(() => {
    if (eligible.current === null) {
      if (matchMedia('(prefers-reduced-motion: reduce)').matches) { eligible.current = false; return; }
      try {
        eligible.current = !sessionStorage.getItem('stocksense-intro-seen');
        sessionStorage.setItem('stocksense-intro-seen', '1');
      } catch { eligible.current = false; } // Restricted storage must never obstruct navigation.
    }
    if (!eligible.current) return;
    setVisible(true);
    const timer = setTimeout(() => setVisible(false), 1900);
    return () => clearTimeout(timer);
  }, []);
  if (!visible) return null;
  return <div className="brand-intro" aria-label="StockSense AI introduction">
    <div className="intro-particles" aria-hidden="true">{[0,1,2,3,4,5,6,7].map(i=><i key={i} style={{left:`${12+i*11}%`,top:`${20+(i*23)%65}%`,animationDelay:`${i*70}ms`}}/>)}</div>
    <div className="intro-composition"><div className="intro-symbol"><Logo size={156} animated/><span className="intro-pulse"/></div><p>StockSense <span>AI</span></p><small>Predict. Optimize. Grow.</small></div>
    <button className="intro-skip" onClick={()=>setVisible(false)}>Skip introduction <span>↗</span></button>
  </div>;
}
