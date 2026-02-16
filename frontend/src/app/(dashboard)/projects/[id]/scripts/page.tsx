'use client';

import { useParams } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Plus, FileText } from 'lucide-react';

export default function ScriptsPage() {
  const params = useParams();
  const projectId = params.id as string;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold mb-2">Scripts</h1>
          <p className="text-slate-400">Generate and manage video scripts</p>
        </div>
        <Button className="gap-2">
          <Plus className="h-4 w-4" />
          Generate Script
        </Button>
      </div>

      <Card>
        <CardContent className="py-12">
          <div className="text-center">
            <FileText className="h-12 w-12 text-slate-600 mx-auto mb-4" />
            <h3 className="text-lg font-semibold mb-2">No scripts yet</h3>
            <p className="text-slate-400 mb-4">
              Generate your first script to create short video clips
            </p>
            <Button>
              <Plus className="h-4 w-4 mr-2" />
              Generate Script
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
