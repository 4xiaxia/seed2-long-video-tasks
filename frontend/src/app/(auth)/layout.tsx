import { Video } from 'lucide-react';
import Link from 'next/link';

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen bg-slate-900 flex flex-col">
      <header className="border-b border-slate-800 p-4">
        <Link href="/" className="flex items-center gap-2">
          <Video className="h-8 w-8 text-indigo-500" />
          <span className="text-xl font-bold">Video Clipper</span>
        </Link>
      </header>
      <div className="flex-1 flex items-center justify-center p-4">{children}</div>
    </div>
  );
}
