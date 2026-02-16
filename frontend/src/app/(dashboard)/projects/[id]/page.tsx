'use client';

import { useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { useProject } from '@/hooks/useProjects';
import { useProjectStore } from '@/stores/projectStore';
import { Skeleton } from '@/components/ui/skeleton';
import {
  Video,
  FileText,
  Film,
  Download,
  Play,
  BarChart3,
  ArrowRight,
} from 'lucide-react';
import { formatDuration, formatFileSize, formatRelativeTime } from '@/lib/utils';

export default function ProjectDetailPage() {
  const params = useParams();
  const router = useRouter();
  const projectId = params.id as string;
  const { project, isLoading } = useProject(projectId);
  const { setCurrentProject } = useProjectStore();

  useEffect(() => {
    if (project) {
      setCurrentProject(project);
    }
  }, [project, setCurrentProject]);

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-64" />
        <div className="grid md:grid-cols-2 gap-6">
          <Skeleton className="h-64" />
          <Skeleton className="h-64" />
        </div>
      </div>
    );
  }

  if (!project) {
    return (
      <div className="text-center py-12">
        <p className="text-slate-400 mb-4">Project not found</p>
        <Button onClick={() => router.push('/dashboard/projects')}>Back to Projects</Button>
      </div>
    );
  }

  const statusColor = {
    CREATED: 'bg-slate-600/20 text-slate-400',
    UPLOADING: 'bg-blue-600/20 text-blue-400',
    PROCESSING: 'bg-yellow-600/20 text-yellow-400',
    ANALYZING: 'bg-purple-600/20 text-purple-400',
    READY: 'bg-green-600/20 text-green-400',
    FAILED: 'bg-red-600/20 text-red-400',
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-3xl font-bold mb-2">{project.name}</h1>
          <p className="text-slate-400">{project.description || 'No description'}</p>
          <div className="flex items-center gap-3 mt-3">
            <Badge className={statusColor[project.status]}>{project.status}</Badge>
            <span className="text-sm text-slate-400">
              Created {formatRelativeTime(project.createdAt)}
            </span>
          </div>
        </div>
      </div>

      {/* Video Info Card */}
      {project.video && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Video className="h-5 w-5" />
              Video Information
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid md:grid-cols-2 gap-6">
              <div className="aspect-video bg-slate-900 rounded-lg overflow-hidden">
                {project.video.thumbnailUrl ? (
                  <img
                    src={project.video.thumbnailUrl}
                    alt={project.name}
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center">
                    <Video className="h-16 w-16 text-slate-600" />
                  </div>
                )}
              </div>
              <div className="space-y-3">
                <div>
                  <p className="text-sm text-slate-400">Filename</p>
                  <p className="font-medium">{project.video.originalFilename}</p>
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <p className="text-sm text-slate-400">Duration</p>
                    <p className="font-medium">{formatDuration(project.video.duration)}</p>
                  </div>
                  <div>
                    <p className="text-sm text-slate-400">Size</p>
                    <p className="font-medium">{formatFileSize(project.video.size)}</p>
                  </div>
                  <div>
                    <p className="text-sm text-slate-400">Resolution</p>
                    <p className="font-medium">
                      {project.video.width}x{project.video.height}
                    </p>
                  </div>
                  <div>
                    <p className="text-sm text-slate-400">FPS</p>
                    <p className="font-medium">{project.video.fps}</p>
                  </div>
                </div>
              </div>
            </div>

            {project.video.status === 'PROCESSING' && (
              <div className="mt-4 space-y-2">
                <div className="flex justify-between text-sm">
                  <span>Processing video...</span>
                  <span>{project.video.processingProgress || 0}%</span>
                </div>
                <Progress value={project.video.processingProgress || 0} />
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Action Cards */}
      <div className="grid md:grid-cols-3 gap-6">
        <Link href={`/dashboard/projects/${projectId}/analysis`}>
          <Card className="hover:bg-slate-800 transition-colors cursor-pointer h-full">
            <CardContent className="pt-6">
              <div className="flex items-start gap-4">
                <div className="h-12 w-12 bg-purple-600/20 rounded-lg flex items-center justify-center">
                  <BarChart3 className="h-6 w-6 text-purple-400" />
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold mb-1">Video Analysis</h3>
                  <p className="text-sm text-slate-400 mb-3">
                    View AI-generated analysis, scenes, and key moments
                  </p>
                  <div className="flex items-center text-sm text-indigo-400">
                    View Analysis <ArrowRight className="h-4 w-4 ml-1" />
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </Link>

        <Link href={`/dashboard/projects/${projectId}/scripts`}>
          <Card className="hover:bg-slate-800 transition-colors cursor-pointer h-full">
            <CardContent className="pt-6">
              <div className="flex items-start gap-4">
                <div className="h-12 w-12 bg-indigo-600/20 rounded-lg flex items-center justify-center">
                  <FileText className="h-6 w-6 text-indigo-400" />
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold mb-1">Scripts</h3>
                  <p className="text-sm text-slate-400 mb-3">
                    Generate and manage video scripts for different platforms
                  </p>
                  <div className="flex items-center text-sm text-indigo-400">
                    Manage Scripts <ArrowRight className="h-4 w-4 ml-1" />
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </Link>

        <Link href={`/dashboard/projects/${projectId}/editor`}>
          <Card className="hover:bg-slate-800 transition-colors cursor-pointer h-full">
            <CardContent className="pt-6">
              <div className="flex items-start gap-4">
                <div className="h-12 w-12 bg-pink-600/20 rounded-lg flex items-center justify-center">
                  <Film className="h-6 w-6 text-pink-400" />
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold mb-1">Timeline Editor</h3>
                  <p className="text-sm text-slate-400 mb-3">
                    Edit your video clips on the timeline
                  </p>
                  <div className="flex items-center text-sm text-indigo-400">
                    Open Editor <ArrowRight className="h-4 w-4 ml-1" />
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </Link>
      </div>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
        </CardHeader>
        <CardContent className="flex gap-3">
          {project.video && (
            <Button variant="outline" className="gap-2">
              <Play className="h-4 w-4" />
              Preview Video
            </Button>
          )}
          <Link href={`/dashboard/projects/${projectId}/export`}>
            <Button variant="outline" className="gap-2">
              <Download className="h-4 w-4" />
              Export
            </Button>
          </Link>
        </CardContent>
      </Card>
    </div>
  );
}
