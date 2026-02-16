'use client';

import { useParams } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { useExportProfiles, useExport } from '@/hooks/useExport';
import { Download, CheckCircle, Clock, AlertCircle } from 'lucide-react';

export default function ExportPage() {
  const params = useParams();
  const projectId = params.id as string;
  const { profiles } = useExportProfiles();
  const { exportJobs, createExport, isExporting } = useExport(projectId);

  const handleExport = async (profileId: string) => {
    try {
      await createExport({ profileId });
    } catch (error) {
      console.error('Export failed:', error);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold mb-2">Export Video</h1>
        <p className="text-slate-400">Choose an export profile for your platform</p>
      </div>

      {/* Export Profiles */}
      <div className="grid md:grid-cols-3 gap-6">
        {profiles.map((profile) => (
          <Card key={profile.id}>
            <CardHeader>
              <CardTitle className="text-lg">{profile.name}</CardTitle>
              <CardDescription>{profile.platform}</CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="space-y-1 text-sm">
                <div className="flex justify-between">
                  <span className="text-slate-400">Resolution</span>
                  <span className="font-medium">
                    {profile.settings.width}x{profile.settings.height}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">FPS</span>
                  <span className="font-medium">{profile.settings.fps}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Quality</span>
                  <span className="font-medium">{profile.settings.quality}</span>
                </div>
              </div>
              <Button
                className="w-full"
                onClick={() => handleExport(profile.id)}
                disabled={isExporting}
              >
                <Download className="h-4 w-4 mr-2" />
                Export
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Export History */}
      {exportJobs.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle>Export History</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {exportJobs.map((job) => (
                <div
                  key={job.id}
                  className="flex items-center justify-between p-4 bg-slate-800 rounded-lg"
                >
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <p className="font-medium">{job.profile?.name}</p>
                      {job.status === 'COMPLETED' && (
                        <Badge className="bg-green-600/20 text-green-400">
                          <CheckCircle className="h-3 w-3 mr-1" />
                          Completed
                        </Badge>
                      )}
                      {job.status === 'PROCESSING' && (
                        <Badge className="bg-yellow-600/20 text-yellow-400">
                          <Clock className="h-3 w-3 mr-1" />
                          Processing
                        </Badge>
                      )}
                      {job.status === 'FAILED' && (
                        <Badge className="bg-red-600/20 text-red-400">
                          <AlertCircle className="h-3 w-3 mr-1" />
                          Failed
                        </Badge>
                      )}
                    </div>
                    {job.status === 'PROCESSING' && (
                      <Progress value={job.progress} className="h-2" />
                    )}
                  </div>
                  {job.status === 'COMPLETED' && job.outputUrl && (
                    <Button variant="outline" size="sm" asChild>
                      <a href={job.outputUrl} download>
                        <Download className="h-4 w-4 mr-2" />
                        Download
                      </a>
                    </Button>
                  )}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
