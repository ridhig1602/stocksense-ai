import { LayoutDashboard, Database, ChartNoAxesCombined, TrendingUp, Boxes, Sparkles, SlidersHorizontal, FileText, FlaskConical } from 'lucide-react';
export const modules = [
 {id:'overview',name:'Executive dashboard',icon:LayoutDashboard,phase:1,description:'Actual computed business performance and coverage.'},
 {id:'data',name:'Data Studio',icon:Database,phase:2,description:'Upload CSV and XLSX files, map columns, validate quality, and download cleaned datasets.'},
 {id:'analytics',name:'Business analytics',icon:ChartNoAxesCombined,phase:2,description:'Explore sales trends, product performance, seasonality, and calculated business observations.'},
 {id:'laboratory',name:'ML Laboratory',icon:FlaskConical,phase:3,description:'Compare fitted forecasting models using chronological validation and held-out test evidence.'},
 {id:'forecasts',name:'Demand forecasts',icon:TrendingUp,phase:3,description:'Train and compare forecasting models using chronological evaluation and generate product demand forecasts.'},
 {id:'inventory',name:'Inventory intelligence',icon:Boxes,phase:4,description:'Calculate safety stock, reorder points, recommended purchases, and inventory risk.'},
 {id:'copilot',name:'Business Copilot',icon:Sparkles,phase:7,description:'Ask supported questions to retrieve calculated business insights. Deterministic analytics, without a generative LLM.'},
 {id:'scenarios',name:'Scenario simulator',icon:SlidersHorizontal,phase:5,description:'Explore hypothetical proportional changes in demand, realized pricing, and unit costs.'},
 {id:'reports',name:'Reports',icon:FileText,phase:8,description:'Download calculated business summaries as PDF and CSV, with provenance and assumptions.'},
];
export function modulePath(id: string) { return id === 'overview' ? '/workspace' : `/workspace/${id}`; }
