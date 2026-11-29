import type { Metadata } from 'next';
import '@fontsource-variable/geist';
import './globals.css';
import './marketing.css';
import './data.css';

export const metadata: Metadata = {
  title: 'StockSense AI | Predict. Optimize. Grow.',
  description: 'Demand forecasting, inventory optimization, and business intelligence for SMEs. Explore the StockSense AI development preview.',
  icons: { icon: [{ url:'/brand/favicon.svg', type:'image/svg+xml' }, { url:'/brand/icon-192.png',sizes:'192x192',type:'image/png' }], apple:'/brand/icon-180.png' },
  manifest: '/manifest.webmanifest',
  openGraph: { title:'StockSense AI — Stop guessing. Start predicting.', description:'Intelligence for the business you’re building.', images:[{url:'/brand/social.png',width:1200,height:630,alt:'StockSense AI official logo and Stop guessing. Start predicting. wordmark'}], type:'website' },
  twitter:{card:'summary_large_image',title:'StockSense AI',images:['/brand/social.png']},
  metadataBase: new URL(process.env.NEXT_PUBLIC_SITE_URL || 'http://localhost:3000'),
};
const themeBoot = `(function(){try{var t=localStorage.getItem('stocksense-theme');document.documentElement.dataset.theme=t==='light'||t==='dark'?t:location.pathname.startsWith('/workspace')?'light':'dark'}catch(e){document.documentElement.dataset.theme=location.pathname.startsWith('/workspace')?'light':'dark'}})()`;
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en" data-scroll-behavior="smooth" suppressHydrationWarning><head><script dangerouslySetInnerHTML={{__html:themeBoot}}/></head><body>{children}</body></html>;
}
