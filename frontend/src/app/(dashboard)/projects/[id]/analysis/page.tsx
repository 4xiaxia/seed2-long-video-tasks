'use client';

import { useParams } from 'next/navigation';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { useVideoAnalysis } from '@/hooks/useVideo';
import { Skeleton } from '@/components/ui/skeleton';
import { BarChart3, Clock, Tag, MessageSquare } from 'lucide-react';
import { formatTime } from '@/lib/utils';

export default function AnalysisPage() {
  const params = useParams();
  const projectId = params.id as string;
  const { analysis, isLoading } = useVideoAnalysis(projectId, 'video-id'); // Replace with actual video ID

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-64" />
        <Skeleton className="h-96" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold mb-2">Video Analysis</h1>
        <p className="text-slate-400">AI-powered insights from your video</p>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        {/* Scenes */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <BarChart3 className="h-5 w-5" />
              Detected Scenes
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {analysis?.scenes.map((scene) => (
                <div key={scene.id} className="p-3 bg-slate-800 rounded-lg">
                  <div className="flex items-start justify-between mb-2">
                    <div>
                      <Badge variant="secondary" className="mb-1">
                        {scene.type}
                      </Badge>
                      <p className="text-sm text-slate-400">
                        {formatTime(scene.startTime)} - {formatTime(scene.endTime)}
                      </p>
                    </div>
                    <span className="text-xs text-slate-500">
                      {Math.round(scene.confidence * 100)}%
                    </span>
                  </div>
                  {scene.description && (
                    <p className="text-sm">{scene.description}</p>
                  )}
                </div>
              )) || (
                <p className="text-sm text-slate-400 text-center py-8">
                  No scenes detected yet
                </p>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Key Moments */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Clock className="h-5 w-5" />
              Key Moments
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {analysis?.keyMoments.map((moment) => (
                <div key={moment.id} className="p-3 bg-slate-800 rounded-lg">
                  <div className="flex items-start justify-between mb-2">
                    <div>
                      <Badge variant="secondary" className="mb-1">
                        {moment.type}
                      </Badge>
                      <p className="text-sm text-slate-400">
                        {formatTime(moment.timestamp)}
                      </p>
                    </div>
                    <span className="text-xs bg-indigo-600/20 text-indigo-400 px-2 py-1 rounded">
                      {Math.round(moment.importance * 100)}%
                    </span>
                  </div>
                  <p className="text-sm">{moment.description}</p>
                </div>
              )) || (
                <p className="text-sm text-slate-400 text-center py-8">
                  No key moments detected yet
                </p>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Transcript */}
        {analysis?.transcript && (
          <Card className="md:col-span-2">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <MessageSquare className="h-5 w-5" />
                Transcript
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="max-h-96 overflow-y-auto space-y-2">
                {analysis.transcript.segments.map((segment) => (
                  <div key={segment.id} className="flex gap-3">
                    <span className="text-sm text-slate-400 font-mono shrink-0">
                      {formatTime(segment.startTime)}
                    </span>
                    <p className="text-sm">{segment.text}</p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
