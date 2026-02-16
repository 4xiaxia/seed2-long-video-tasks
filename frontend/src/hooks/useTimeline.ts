import { useTimelineStore } from '@/stores/timelineStore';

export function useTimeline() {
  const {
    timeline,
    playhead,
    isPlaying,
    zoom,
    selectedClipId,
    selectedTrackId,
    setPlayhead,
    setIsPlaying,
    setZoom,
    setSelectedClip,
    setSelectedTrack,
    addTrack,
    updateTrack,
    removeTrack,
    addClip,
    updateClip,
    removeClip,
    moveClip,
  } = useTimelineStore();

  const play = () => setIsPlaying(true);
  const pause = () => setIsPlaying(false);
  const togglePlay = () => setIsPlaying(!isPlaying);

  const seek = (time: number) => {
    setPlayhead(Math.max(0, Math.min(time, timeline?.duration || 0)));
  };

  const zoomIn = () => setZoom(Math.min(zoom * 1.2, 5));
  const zoomOut = () => setZoom(Math.max(zoom / 1.2, 0.1));
  const resetZoom = () => setZoom(1);

  return {
    timeline,
    playhead,
    isPlaying,
    zoom,
    selectedClipId,
    selectedTrackId,
    play,
    pause,
    togglePlay,
    seek,
    setPlayhead,
    zoomIn,
    zoomOut,
    resetZoom,
    setSelectedClip,
    setSelectedTrack,
    addTrack,
    updateTrack,
    removeTrack,
    addClip,
    updateClip,
    removeClip,
    moveClip,
  };
}
