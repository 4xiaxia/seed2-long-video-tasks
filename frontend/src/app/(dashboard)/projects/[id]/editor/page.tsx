'use client';

import { useParams } from 'next/navigation';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Play, Pause, SkipBack, SkipForward, ZoomIn, ZoomOut } from 'lucide-react';
import { useTimeline } from '@/hooks/useTimeline';

export default function EditorPage() {
  const params = useParams();
  const projectId = params.id as string;
  const { isPlaying, togglePlay, zoomIn, zoomOut } = useTimeline();

  return (
    <div className="h-[calc(100vh-8rem)] flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Timeline Editor</h1>
        <div className="flex items-center gap-2">
          <Button variant="outline" size="sm">
            Save
          </Button>
          <Button size="sm">Export</Button>
        </div>
      </div>

      {/* Video Preview */}
      <Card className="flex-1">
        <CardContent className="h-full p-0">
          <div className="h-full bg-slate-900 rounded-lg flex items-center justify-center">
            <p className="text-slate-500">Video Preview Area</p>
          </div>
        </CardContent>
      </Card>

      {/* Timeline Controls */}
      <Card>
        <CardContent className="p-4">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Button variant="outline" size="icon" onClick={togglePlay}>
                {isPlaying ? (
                  <Pause className="h-4 w-4" />
                ) : (
                  <Play className="h-4 w-4" />
                )}
              </Button>
              <Button variant="outline" size="icon">
                <SkipBack className="h-4 w-4" />
              </Button>
              <Button variant="outline" size="icon">
                <SkipForward className="h-4 w-4" />
              </Button>
              <span className="text-sm font-mono ml-4">00:00:00</span>
            </div>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="icon" onClick={zoomOut}>
                <ZoomOut className="h-4 w-4" />
              </Button>
              <Button variant="outline" size="icon" onClick={zoomIn}>
                <ZoomIn className="h-4 w-4" />
              </Button>
            </div>
          </div>

          {/* Timeline Tracks */}
          <div className="space-y-2">
            <div className="timeline-track">
              <div className="timeline-playhead" style={{ left: '0%' }}></div>
              <p className="text-xs text-slate-400 px-2 py-1">Video Track</p>
            </div>
            <div className="timeline-track">
              <p className="text-xs text-slate-400 px-2 py-1">Audio Track</p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
