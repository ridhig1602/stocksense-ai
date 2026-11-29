import { Workspace } from '@/components/workspace';
import { notFound } from 'next/navigation';

const modules = ['data','analytics','forecasts','inventory','copilot','scenarios','reports','laboratory'];
// Only public shell destinations exist at this milestone. Reject unknown paths
// before the loading boundary can start a streamed 200 response.
export const dynamicParams = false;
export function generateStaticParams() {
  return [{ module: [] }, ...modules.map(name => ({ module: [name] }))];
}
export default async function Page({ params }: { params: Promise<{ module?: string[] }> }) {
  const { module } = await params;
  if (module && (module.length !== 1 || !modules.includes(module[0]))) notFound();
  return <Workspace active={module?.[0] ?? 'overview'}/>;
}
