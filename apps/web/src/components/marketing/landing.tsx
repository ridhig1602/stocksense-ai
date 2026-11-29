'use client';
import Link from 'next/link';
import { useEffect, useRef, useState } from 'react';
import { ArrowUpRight, ArrowRight, Check, ChevronRight, Database, FileText, Boxes, ChartNoAxesCombined, Cpu, ShieldCheck, SlidersHorizontal, Sparkles, Network, Layers3, Command, Menu, X, Factory, Package, Store } from 'lucide-react';
import { Brand, Logo } from '@/components/brand/logo';
import { BrandIntro } from '@/components/brand/intro';
import { ThemeToggle } from '@/components/theme-toggle';
import { Button } from '@/components/ui/button';
import { DemoButton } from '../data/demo-button';
import { ForecastChart } from './forecast-chart';

const steps = [
  {icon:Database, title:'Connect', detail:'Raw sales & inventory'},
  {icon:Layers3, title:'Prepare', detail:'Clean, validate, structure'},
  {icon:Cpu, title:'Learn', detail:'Compare ML models'},
  {icon:ChartNoAxesCombined, title:'Predict', detail:'Estimate future demand'},
  {icon:Boxes, title:'Optimize', detail:'Plan stock & purchases'},
  {icon:Sparkles, title:'Decide', detail:'Understand the next move'},
];
const cases = {
  Manufacturing: {icon:Factory, title:'Keep production moving.', text:'Connect demand signals to the materials and finished goods your production schedule depends on.', items:['Seasonal production planning','Supplier lead-time awareness','Finished-goods demand']},
  Distribution: {icon:Package, title:'Bring clarity to every SKU.', text:'Understand product movement across a growing catalogue and plan your next purchase with context.', items:['Fast and slow movers','Reorder priorities','Inventory tied-up capital']},
  Retail: {icon:Store, title:'Make room for what sells.', text:'Explore product demand, seasonal patterns, and inventory tradeoffs across your retail business.', items:['Category performance','Promotion associations','Stock availability']},
};

export function Landing() {
  const [menu, setMenu]=useState(false);
  const root=useRef<HTMLDivElement>(null);
  useEffect(()=>{
    if(matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{
      if(entry.isIntersecting){entry.target.classList.add('revealed');observer.unobserve(entry.target);}
    }),{threshold:.08});
    root.current?.querySelectorAll('.reveal').forEach(el=>{el.classList.add('reveal-ready');observer.observe(el);});
    return ()=>observer.disconnect();
  },[]);
  return <div className="marketing" ref={root}>
    <BrandIntro/><div className="reading-progress" aria-hidden="true"/>
    <a href="#content" className="skip-link">Skip to content</a>
    <header className="marketing-header"><div className="marketing-nav container">
      <Link href="/" aria-label="StockSense AI home"><Brand/></Link>
      <nav className={`marketing-links ${menu?'open':''}`} aria-label="Main navigation">
        {[['Product','#product'],['How it works','#workflow'],['For your business','#business']].map(([name,href])=><a key={href} href={href} onClick={()=>setMenu(false)}>{name}</a>)}
      </nav>
      <div className="marketing-nav-actions"><ThemeToggle defaultTheme="dark"/><Button variant="outline" asChild><Link href="/workspace">Open workspace <ArrowUpRight size={14}/></Link></Button><Button variant="ghost" className="mobile-menu" aria-label={menu?'Close menu':'Open menu'} aria-expanded={menu} onClick={()=>setMenu(!menu)}>{menu?<X size={19}/>:<Menu size={19}/>}</Button></div>
    </div></header>
    <main id="content">
      <Hero/>
      <div className="principles container"><span>BUILT FOR THE WAY<br/>SMALL BUSINESSES GROW.</span><p><ShieldCheck size={16}/> Transparent by design</p><p><Network size={16}/> Connected decisions</p><p><Cpu size={16}/> Intelligence with context</p></div>
      <section id="product" className="section container reveal">
        <div className="section-top"><div><p className="eyebrow"><span/> A CLEARER PICTURE</p><h2>Less uncertainty.<br/><span className="dim">More room to grow.</span></h2></div><p className="section-copy">Sales in one spreadsheet. Stock in another.<br/>Bring the signals together in one intelligent workspace.</p></div>
        <div className="bento-grid">
          <Bento className="bento-forecast" icon={ChartNoAxesCombined} title="See demand taking shape" text="From historical patterns to what might come next. Compare models, inspect uncertainty, and plan with context." phase="03">
            <div className="mini-chart"><div className="mini-chart-top"><span>Demand forecasting</span><span className="cyan">Illustrative curve</span></div><ForecastChart compact/></div>
          </Bento>
          <Bento className="bento-inventory" icon={Boxes} title="The right stock. The right time." text="Understand inventory risk and the calculation behind each reorder recommendation." phase="04">
            <div className="inventory-mini"><div><span>Packaging sleeve</span><span className="risk-label">Low coverage</span></div><div className="inventory-track"><i/><span/></div><div className="inventory-mini-label"><span>On-hand inventory</span><span>Reorder point</span></div><p><ArrowUpRight size={13}/> Illustrative inventory signal</p></div>
          </Bento>
          <Bento className="bento-copilot" icon={Sparkles} title="Ask a better business question" text="A copilot designed to explain your data, with grounded answers and transparent limitations." phase="07">
            <div className="mini-conversation"><p>What should I reorder today?</p><div><Logo size={24}/><span>Start with products below their reorder point. Review demand and supplier lead time together.</span></div><small>Scripted preview · no business data accessed</small></div>
          </Bento>
          <Bento icon={ChartNoAxesCombined} title="Follow the whole picture" text="Explore revenue, categories, and product performance." phase="02"><div className="category-bars" aria-label="Illustrative category composition">{[82,59,38].map((v,i)=><div key={v}><span>{['Packaging','Materials','Components'][i]}</span><i style={{width:`${v}%`}}/></div>)}</div></Bento>
          <Bento icon={SlidersHorizontal} title="Explore the what-ifs" text="Compare hypothetical demand and replenishment scenarios." phase="05"><div className="scenario-mini"><div><span>Baseline</span><i/></div><div><span>Demand +20%</span><i/></div><small>Hypothetical comparison</small></div></Bento>
          <Bento icon={Network} title="Understand the why" text="Inspect model drivers. Associations, never assumed causation." phase="07"><div className="drivers-mini">{['Recent demand','Weekday','Seasonality'].map((d,i)=><div key={d}><span>{d}</span><i style={{width:`${60-i*15}%`}}/></div>)}</div></Bento>
          <Bento className="bento-small" icon={Database} title="Good insight starts with good data" text="CSV and Excel ingestion with validation, cleaning, and quality checks." phase="02"><div className="file-flow"><span>.csv</span><span>.xlsx</span><ArrowRight size={16}/><span className="file-clean"><Check size={14}/> Structured data</span></div></Bento>
          <Bento className="bento-small" icon={FileText} title="Take the insight with you" text="Share clear reports with the people making decisions." phase="08"><div className="report-mini"><FileText size={23}/><span>Business intelligence report<small>PDF · Excel · CSV exports planned</small></span><ArrowUpRight size={17}/></div></Bento>
        </div>
        <p className="section-note">Product capabilities are planned. All miniature visualizations above are illustrative.</p>
      </section>
      <section id="workflow" className="workflow-section"><div className="container reveal"><div className="section-top"><div><p className="eyebrow"><span/> FROM SIGNAL TO STRATEGY</p><h2>Your data has a story.<br/><span className="dim">Follow the thread.</span></h2></div><p className="section-copy">A transparent workflow, from the first uploaded row to a recommendation you can understand.</p></div><ol className="workflow-steps">{steps.map(({icon:Icon,title,detail},i)=><li key={title} style={{'--step':i} as React.CSSProperties}><span className="workflow-number">0{i+1}</span><div className="workflow-icon"><Icon size={22}/></div><h3>{title}</h3><p>{detail}</p>{i<5&&<ChevronRight className="workflow-arrow" size={16}/>}</li>)}</ol><div className="workflow-foot"><span><span className="status-dot"/> Application foundation available</span><span>Data-to-decision pipeline · planned across Phases 2–8</span></div></div></section>
      <section className="section container reveal"><div className="engine-grid"><div className="engine-copy"><p className="eyebrow"><span/> INTELLIGENCE YOU CAN INSPECT</p><h2>A forecast should<br/>earn your confidence.</h2><p className="section-copy">The forecasting lab is designed around honest evaluation. Compare a simple baseline with machine learning, then inspect the evidence behind the selection.</p><ul className="engine-principles"><li><Check size={16}/> Time-ordered validation</li><li><Check size={16}/> Model selection on validation data</li><li><Check size={16}/> Separate, held-out test results</li></ul><Link href="/workspace/forecasts" className="text-link">Explore the forecasting roadmap <ArrowUpRight size={16}/></Link></div><div className="engine-console"><div className="console-top"><span><Cpu size={16}/> Forecasting lab</span><span className="pill">Planned · Phase 3</span></div><div className="model-table"><div><span>MODEL</span><span>EVALUATION</span></div>{['Seasonal naive','Linear regression','Random forest','XGBoost'].map((m,i)=><div key={m}><span><i className={`model-dot dot-${i}`}/>{m}</span><span>Awaiting data</span></div>)}</div><div className="console-foot"><ShieldCheck size={15}/><p>No models trained. No performance metrics claimed.<br/><span>Real comparisons begin with a validated dataset.</span></p></div></div></div></section>
      <section className="copilot-section container reveal"><div><p className="eyebrow"><span/> A CONVERSATION WITH CONTEXT</p><h2>From “what happened?”<br/>to “what next?”</h2><p className="section-copy">Business questions deserve understandable answers. Explore the kinds of questions StockSense AI is being built to help with.</p><span className="pill">Scripted preview · Copilot planned for Phase 7</span></div><CopilotPreview/></section>
      <UseCases/>
      <section className="final-cta container reveal"><Logo size={55}/><p className="eyebrow">PREDICT. OPTIMIZE. GROW.</p><h2>Your next chapter.<br/><span className="gradient-text">In clearer focus.</span></h2><p>Explore the foundation of a more informed business.</p><Button asChild><Link href="/workspace">Step inside StockSense AI <ArrowRight size={17}/></Link></Button><small>Local development preview · No account required</small></section>
    </main>
    <footer className="marketing-footer container"><div><Link href="/" aria-label="StockSense AI home"><Brand/></Link><p>Intelligence for the business you’re building.</p></div><nav aria-label="Footer navigation"><a href="#product">Product</a><a href="#workflow">How it works</a><Link href="/workspace">Workspace <ArrowUpRight size={13}/></Link></nav><div className="footer-bottom"><span>© {new Date().getFullYear()} StockSense AI</span><span>Samsung Innovation Campus capstone · In development</span><span className="footer-signature"><i/> Designed for informed decisions.</span></div></footer>
  </div>;
}

function Hero() {
  const ref=useRef<HTMLElement>(null);
  const [horizon,setHorizon]=useState(30);
  const [view,setView]=useState<'demand'|'inventory'>('demand');
  function spotlight(event:React.PointerEvent<HTMLElement>) {
    if(event.pointerType!=='mouse'||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
    const bounds=event.currentTarget.getBoundingClientRect();
    ref.current?.style.setProperty('--pointer-x',`${event.clientX-bounds.left}px`);
    ref.current?.style.setProperty('--pointer-y',`${event.clientY-bounds.top}px`);
  }
  return <section className="hero-section" ref={ref} onPointerMove={spotlight}>
    <div className="hero-grid" aria-hidden="true"/><div className="hero-glow" aria-hidden="true"/>
    <div className="hero-content container"><a className="release-pill" href="#product"><span className="status-dot"/> Intelligence for your next move <ArrowRight size={12}/></a><h1><span>Stop guessing.</span><span className="gradient-text">Start predicting.</span></h1><p className="hero-description">Transform raw business data into intelligent decisions with AI-powered demand forecasting, inventory optimization and business intelligence.</p><div className="hero-actions"><DemoButton/><Button asChild><Link href="/workspace">Explore the workspace <ArrowUpRight size={17}/></Link></Button><Button variant="outline" asChild><a href="#interactive-demo">See the product vision <ArrowRight size={16}/></a></Button></div><div className="hero-note"><span>No account required</span><i/><span>Live local demo</span><i/><span>Built for your business</span></div></div>
    <div className="preview-stage container" id="interactive-demo"><div className="dashboard-preview"><div className="preview-toolbar"><Brand size={25}/><div className="preview-breadcrumb">Workspace <ChevronRight size={12}/> Intelligence overview</div><span className="demo-label"><i/> Illustrative demo</span></div><div className="preview-layout"><div className="preview-rail" aria-hidden="true"><ChartNoAxesCombined/><Database/><Boxes/><Sparkles/><SlidersHorizontal/><span/><Logo size={24}/></div><div className="preview-body"><div className="preview-heading"><div><span className="eyebrow">AHEAD OF THE CURVE</span><h2>{view==='demand'?'Demand, in perspective.':'Inventory, in balance.'}</h2></div><div className="segmented" aria-label="Preview view">{(['demand','inventory'] as const).map(v=><button key={v} aria-pressed={view===v} onClick={()=>setView(v)}>{v==='demand'?'Demand':'Inventory'}</button>)}</div></div>
    {view==='demand'?<><div className="preview-chart-header"><div className="chart-legend"><span><i/> Historical</span><span><i/> Forecast illustration</span></div><div className="horizon-switch" aria-label="Illustrative forecast horizon">{[7,30,90].map(n=><button key={n} aria-pressed={horizon===n} onClick={()=>setHorizon(n)}>{n}D</button>)}</div></div><ForecastChart horizon={horizon}/></>:<div className="inventory-preview"><div className="inventory-table-head"><span>Example product</span><span>Illustrative coverage</span><span>Signal</span></div>{[['Corrugated box','Needs review',23],['Packaging sleeve','Balanced',66],['Protective wrap','Excess cover',92]].map(([name,status,value])=><div className="inventory-table-row" key={name}><span>{name}</span><div><i style={{width:`${value}%`}}/></div><span className={`inventory-signal signal-${value}`}>{status}</span></div>)}</div>}
    <div className="preview-disclaimer"><ShieldCheck size={13}/><span>Concept visualization only. No dataset connected. No trained forecasts.</span><span className="preview-code">SS / 001</span></div></div></div></div><div className="floating-signal"><span className="signal-icon"><Network size={16}/></span><div><small>CONNECTED INTELLIGENCE</small><strong>From patterns to possibilities</strong></div><ArrowUpRight size={16}/></div></div>
  </section>;
}

function Bento({children,icon:Icon,title,text,phase,className=''}:{children:React.ReactNode;icon:typeof Database;title:string;text:string;phase:string;className?:string}) {
  return <article className={`bento-card ${className}`}><div className="bento-top"><Icon size={20}/><span>PHASE {phase} · PLANNED</span></div>{children}<div className="bento-copy"><h3>{title}</h3><p>{text}</p></div></article>;
}
function CopilotPreview() {
  const questions=[{q:'What should I reorder?',a:'A useful starting point: compare inventory position with the reorder point, then account for incoming purchase orders. Your recommendations will need sales, stock, and supplier lead-time data.'},{q:'Why is demand changing?',a:'Look at recent demand, calendar patterns, and promotion history together. Model explanations can highlight associations; they cannot establish causation.'},{q:'Which model should I trust?',a:'Compare chronological validation results with a seasonal baseline. Choose using validation data, then report final performance on a separate, untouched test period.'}];
  const [selected,setSelected]=useState(0);
  return <div className="copilot-preview"><div className="copilot-preview-top"><Logo size={29}/><strong>StockSense Copilot</strong><span className="pill">Preview</span></div><div className="question-chips" aria-label="Sample copilot questions">{questions.map(({q},i)=><button key={q} aria-pressed={i===selected} onClick={()=>setSelected(i)}>{q}</button>)}</div><div className="copilot-answer" aria-live="polite" key={selected}><span className="answer-mark"><Logo size={26}/></span><p>{questions[selected].a}</p></div><div className="copilot-preview-foot"><ShieldCheck size={13}/> Scripted guidance · not generated from business data</div></div>;
}
function UseCases() {
  const [selected,setSelected]=useState<keyof typeof cases>('Manufacturing');
  const current=cases[selected]; const Icon=current.icon;
  return <section id="business" className="section container reveal"><div className="section-top"><div><p className="eyebrow"><span/> BUILT AROUND YOUR REALITY</p><h2>Big-picture intelligence.<br/><span className="dim">Everyday business decisions.</span></h2></div></div><div className="usecase-layout"><div className="usecase-tabs" aria-label="Business use cases">{(Object.keys(cases) as Array<keyof typeof cases>).map(name=>{const ItemIcon=cases[name].icon;return <button key={name} aria-pressed={selected===name} onClick={()=>setSelected(name)}><ItemIcon size={19}/>{name}<ArrowUpRight size={15}/></button>;})}</div><div className="usecase-content" key={selected}><div className="usecase-visual" aria-hidden="true"><div className="orbital-ring"/><div className="orbital-ring second"/><Icon size={46}/><span className="orbit-point one"/><span className="orbit-point two"/><span className="orbit-point three"/></div><div><span className="pill">Intended use case</span><h3>{current.title}</h3><p>{current.text}</p><ul>{current.items.map(item=><li key={item}><Check size={13}/>{item}</li>)}</ul></div></div></div></section>;
}
