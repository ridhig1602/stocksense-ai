'use client';
import { useId } from 'react';

/** Illustrative visual series only: deliberately not model output. */
export function ForecastChart({ horizon = 30, compact = false }: { horizon?: number; compact?: boolean }) {
  const id=useId().replace(/:/g,'');
  const future = horizon === 7 ? 'M480 140 C520 148 540 92 580 103 S650 72 710 62 S780 60 840 36' : horizon === 90 ? 'M480 140 C520 150 540 93 580 110 S640 44 695 63 S760 24 840 22' : 'M480 140 C520 138 535 104 570 112 S630 61 670 76 S740 27 780 44 S820 30 840 22';
  return <svg className="forecast-chart" viewBox="0 0 900 280" role="img" aria-label={`Illustrative ${horizon}-day demand curve; not a trained forecast`}>
    <defs><linearGradient id={`area-${id}`} x1="0" y1="0" x2="0" y2="1"><stop stopColor="#6366F1" stopOpacity=".23"/><stop offset="1" stopColor="#6366F1" stopOpacity="0"/></linearGradient></defs>
    {[40,95,150,205].map((y,i)=><g key={y}><line x1="52" x2="855" y1={y} y2={y} className="chart-gridline"/>{!compact&&<text x="2" y={y+4} className="chart-label">{[150,100,50,0][i]}</text>}</g>)}
    <path d="M52 197 C85 195 89 161 120 174 S170 139 200 152 S246 178 277 128 S320 166 349 116 S395 137 421 103 S464 153 480 140 L480 240 L52 240Z" fill={`url(#area-${id})`}/>
    <path className="chart-history" d="M52 197 C85 195 89 161 120 174 S170 139 200 152 S246 178 277 128 S320 166 349 116 S395 137 421 103 S464 153 480 140" fill="none" stroke="#818CF8" strokeWidth="3"/>
    <path d={`${future} L840 104 C760 114 700 126 650 143 S550 187 480 160Z`} fill="#22D3EE" opacity=".07"/>
    <path key={horizon} className="chart-forecast" d={future} fill="none" stroke="#22D3EE" strokeWidth="3" strokeDasharray="5 7"/>
    <line x1="480" x2="480" y1="12" y2="240" stroke="#94A3B8" opacity=".25" strokeDasharray="4 5"/>
    <circle cx="480" cy="140" r="5" fill="#A5F3FC" stroke="#111827" strokeWidth="3"/>
    {!compact&&<><text x="52" y="268" className="chart-label">Historical demand</text><text x="480" y="268" className="chart-label" textAnchor="middle">Today</text><text x="840" y="268" className="chart-label" textAnchor="end">Next {horizon} days</text></>}
  </svg>;
}
