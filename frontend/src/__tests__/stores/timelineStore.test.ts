import { renderHook, act } from '@testing-library/react';
import { useTimelineStore } from '@/stores/timelineStore';
import type { Timeline, Track, Clip, TrackType } from '@/types';

describe('timelineStore', () => {
  const mockTimeline: Timeline = {
    id: 'timeline-1',
    compositionId: 'comp-1',
    tracks: [],
    duration: 60,
    playhead: 0,
    zoom: 1,
    createdAt: '2024-01-01T00:00:00Z',
    updatedAt: '2024-01-01T00:00:00Z',
  };

  const mockTrack: Track = {
    id: 'track-1',
    timelineId: 'timeline-1',
    type: 'VIDEO' as TrackType,
    name: 'Video Track 1',
    order: 0,
    clips: [],
    locked: false,
    visible: true,
  };

  const mockClip: Clip = {
    id: 'clip-1',
    trackId: 'track-1',
    assetId: 'asset-1',
    startTime: 0,
    endTime: 10,
    duration: 10,
    trimStart: 0,
    trimEnd: 10,
    position: 0,
    effects: [],
    transitions: [],
    metadata: {},
  };

  beforeEach(() => {
    // Reset store state before each test
    const { result } = renderHook(() => useTimelineStore());
    act(() => {
      result.current.reset();
    });
  });

  it('should have correct initial state', () => {
    const { result } = renderHook(() => useTimelineStore());

    expect(result.current.timeline).toBeNull();
    expect(result.current.playhead).toBe(0);
    expect(result.current.isPlaying).toBe(false);
    expect(result.current.zoom).toBe(1);
    expect(result.current.selectedClipId).toBeNull();
    expect(result.current.selectedTrackId).toBeNull();
  });

  it('should set timeline', () => {
    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setTimeline(mockTimeline);
    });

    expect(result.current.timeline).toEqual(mockTimeline);
  });

  it('should set playhead position', () => {
    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setTimeline(mockTimeline);
      result.current.setPlayhead(30);
    });

    expect(result.current.playhead).toBe(30);
    expect(result.current.timeline?.playhead).toBe(30);
  });

  it('should set playing state', () => {
    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setIsPlaying(true);
    });

    expect(result.current.isPlaying).toBe(true);

    act(() => {
      result.current.setIsPlaying(false);
    });

    expect(result.current.isPlaying).toBe(false);
  });

  it('should set zoom level', () => {
    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setTimeline(mockTimeline);
      result.current.setZoom(2.5);
    });

    expect(result.current.zoom).toBe(2.5);
    expect(result.current.timeline?.zoom).toBe(2.5);
  });

  it('should set selected clip ID', () => {
    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setSelectedClip('clip-1');
    });

    expect(result.current.selectedClipId).toBe('clip-1');

    act(() => {
      result.current.setSelectedClip(null);
    });

    expect(result.current.selectedClipId).toBeNull();
  });

  it('should set selected track ID', () => {
    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setSelectedTrack('track-1');
    });

    expect(result.current.selectedTrackId).toBe('track-1');

    act(() => {
      result.current.setSelectedTrack(null);
    });

    expect(result.current.selectedTrackId).toBeNull();
  });

  it('should add a track to timeline', () => {
    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setTimeline(mockTimeline);
      result.current.addTrack(mockTrack);
    });

    expect(result.current.timeline?.tracks).toHaveLength(1);
    expect(result.current.timeline?.tracks[0]).toEqual(mockTrack);
  });

  it('should update a track', () => {
    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setTimeline(mockTimeline);
      result.current.addTrack(mockTrack);
      result.current.updateTrack('track-1', { name: 'Updated Track', locked: true });
    });

    expect(result.current.timeline?.tracks[0].name).toBe('Updated Track');
    expect(result.current.timeline?.tracks[0].locked).toBe(true);
  });

  it('should remove a track', () => {
    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setTimeline(mockTimeline);
      result.current.addTrack(mockTrack);
      result.current.setSelectedTrack('track-1');
    });

    expect(result.current.timeline?.tracks).toHaveLength(1);
    expect(result.current.selectedTrackId).toBe('track-1');

    act(() => {
      result.current.removeTrack('track-1');
    });

    expect(result.current.timeline?.tracks).toHaveLength(0);
    expect(result.current.selectedTrackId).toBeNull();
  });

  it('should add a clip to a track', () => {
    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setTimeline(mockTimeline);
      result.current.addTrack(mockTrack);
      result.current.addClip('track-1', mockClip);
    });

    expect(result.current.timeline?.tracks[0].clips).toHaveLength(1);
    expect(result.current.timeline?.tracks[0].clips[0]).toEqual(mockClip);
  });

  it('should update a clip', () => {
    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setTimeline(mockTimeline);
      result.current.addTrack(mockTrack);
      result.current.addClip('track-1', mockClip);
      result.current.updateClip('clip-1', { startTime: 5, endTime: 15 });
    });

    const updatedClip = result.current.timeline?.tracks[0].clips[0];
    expect(updatedClip?.startTime).toBe(5);
    expect(updatedClip?.endTime).toBe(15);
  });

  it('should remove a clip', () => {
    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setTimeline(mockTimeline);
      result.current.addTrack(mockTrack);
      result.current.addClip('track-1', mockClip);
      result.current.setSelectedClip('clip-1');
    });

    expect(result.current.timeline?.tracks[0].clips).toHaveLength(1);
    expect(result.current.selectedClipId).toBe('clip-1');

    act(() => {
      result.current.removeClip('clip-1');
    });

    expect(result.current.timeline?.tracks[0].clips).toHaveLength(0);
    expect(result.current.selectedClipId).toBeNull();
  });

  it('should move a clip between tracks', () => {
    const secondTrack: Track = {
      ...mockTrack,
      id: 'track-2',
      name: 'Video Track 2',
      order: 1,
    };

    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setTimeline(mockTimeline);
      result.current.addTrack(mockTrack);
      result.current.addTrack(secondTrack);
      result.current.addClip('track-1', mockClip);
    });

    expect(result.current.timeline?.tracks[0].clips).toHaveLength(1);
    expect(result.current.timeline?.tracks[1].clips).toHaveLength(0);

    act(() => {
      result.current.moveClip('clip-1', 'track-2', 15);
    });

    expect(result.current.timeline?.tracks[0].clips).toHaveLength(0);
    expect(result.current.timeline?.tracks[1].clips).toHaveLength(1);
    expect(result.current.timeline?.tracks[1].clips[0].trackId).toBe('track-2');
    expect(result.current.timeline?.tracks[1].clips[0].position).toBe(15);
  });

  it('should handle moving non-existent clip gracefully', () => {
    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setTimeline(mockTimeline);
      result.current.addTrack(mockTrack);
      result.current.moveClip('non-existent-clip', 'track-1', 10);
    });

    // Should not throw error and timeline should remain unchanged
    expect(result.current.timeline?.tracks[0].clips).toHaveLength(0);
  });

  it('should reset store to initial state', () => {
    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setTimeline(mockTimeline);
      result.current.addTrack(mockTrack);
      result.current.setPlayhead(30);
      result.current.setZoom(2);
      result.current.setIsPlaying(true);
      result.current.setSelectedClip('clip-1');
      result.current.setSelectedTrack('track-1');
    });

    // Verify state is modified
    expect(result.current.timeline).not.toBeNull();
    expect(result.current.playhead).toBe(30);
    expect(result.current.zoom).toBe(2);
    expect(result.current.isPlaying).toBe(true);

    act(() => {
      result.current.reset();
    });

    // Verify everything is reset
    expect(result.current.timeline).toBeNull();
    expect(result.current.playhead).toBe(0);
    expect(result.current.isPlaying).toBe(false);
    expect(result.current.zoom).toBe(1);
    expect(result.current.selectedClipId).toBeNull();
    expect(result.current.selectedTrackId).toBeNull();
  });

  it('should handle multiple clips on same track', () => {
    const secondClip: Clip = {
      ...mockClip,
      id: 'clip-2',
      position: 10,
      startTime: 10,
      endTime: 20,
    };

    const { result } = renderHook(() => useTimelineStore());

    act(() => {
      result.current.setTimeline(mockTimeline);
      result.current.addTrack(mockTrack);
      result.current.addClip('track-1', mockClip);
      result.current.addClip('track-1', secondClip);
    });

    expect(result.current.timeline?.tracks[0].clips).toHaveLength(2);
    expect(result.current.timeline?.tracks[0].clips[0].id).toBe('clip-1');
    expect(result.current.timeline?.tracks[0].clips[1].id).toBe('clip-2');
  });
});
