import { create } from 'zustand';
import type { Timeline, Track, Clip } from '@/types';

interface TimelineState {
  timeline: Timeline | null;
  playhead: number;
  isPlaying: boolean;
  zoom: number;
  selectedClipId: string | null;
  selectedTrackId: string | null;

  setTimeline: (timeline: Timeline) => void;
  setPlayhead: (playhead: number) => void;
  setIsPlaying: (isPlaying: boolean) => void;
  setZoom: (zoom: number) => void;
  setSelectedClip: (clipId: string | null) => void;
  setSelectedTrack: (trackId: string | null) => void;
  addTrack: (track: Track) => void;
  updateTrack: (trackId: string, updates: Partial<Track>) => void;
  removeTrack: (trackId: string) => void;
  addClip: (trackId: string, clip: Clip) => void;
  updateClip: (clipId: string, updates: Partial<Clip>) => void;
  removeClip: (clipId: string) => void;
  moveClip: (clipId: string, newTrackId: string, newPosition: number) => void;
  reset: () => void;
}

export const useTimelineStore = create<TimelineState>((set, get) => ({
  timeline: null,
  playhead: 0,
  isPlaying: false,
  zoom: 1,
  selectedClipId: null,
  selectedTrackId: null,

  setTimeline: (timeline) => set({ timeline }),

  setPlayhead: (playhead) => {
    set({ playhead });
    if (get().timeline) {
      set((state) => ({
        timeline: state.timeline ? { ...state.timeline, playhead } : null,
      }));
    }
  },

  setIsPlaying: (isPlaying) => set({ isPlaying }),

  setZoom: (zoom) => {
    set({ zoom });
    if (get().timeline) {
      set((state) => ({
        timeline: state.timeline ? { ...state.timeline, zoom } : null,
      }));
    }
  },

  setSelectedClip: (clipId) => set({ selectedClipId: clipId }),

  setSelectedTrack: (trackId) => set({ selectedTrackId: trackId }),

  addTrack: (track) =>
    set((state) => ({
      timeline: state.timeline
        ? { ...state.timeline, tracks: [...state.timeline.tracks, track] }
        : null,
    })),

  updateTrack: (trackId, updates) =>
    set((state) => ({
      timeline: state.timeline
        ? {
            ...state.timeline,
            tracks: state.timeline.tracks.map((track) =>
              track.id === trackId ? { ...track, ...updates } : track
            ),
          }
        : null,
    })),

  removeTrack: (trackId) =>
    set((state) => ({
      timeline: state.timeline
        ? {
            ...state.timeline,
            tracks: state.timeline.tracks.filter((track) => track.id !== trackId),
          }
        : null,
      selectedTrackId: state.selectedTrackId === trackId ? null : state.selectedTrackId,
    })),

  addClip: (trackId, clip) =>
    set((state) => ({
      timeline: state.timeline
        ? {
            ...state.timeline,
            tracks: state.timeline.tracks.map((track) =>
              track.id === trackId
                ? { ...track, clips: [...track.clips, clip] }
                : track
            ),
          }
        : null,
    })),

  updateClip: (clipId, updates) =>
    set((state) => ({
      timeline: state.timeline
        ? {
            ...state.timeline,
            tracks: state.timeline.tracks.map((track) => ({
              ...track,
              clips: track.clips.map((clip) =>
                clip.id === clipId ? { ...clip, ...updates } : clip
              ),
            })),
          }
        : null,
    })),

  removeClip: (clipId) =>
    set((state) => ({
      timeline: state.timeline
        ? {
            ...state.timeline,
            tracks: state.timeline.tracks.map((track) => ({
              ...track,
              clips: track.clips.filter((clip) => clip.id !== clipId),
            })),
          }
        : null,
      selectedClipId: state.selectedClipId === clipId ? null : state.selectedClipId,
    })),

  moveClip: (clipId, newTrackId, newPosition) =>
    set((state) => {
      if (!state.timeline) return state;

      let clipToMove: Clip | null = null;

      // Find and remove the clip from its current track
      const tracksWithoutClip = state.timeline.tracks.map((track) => {
        const clip = track.clips.find((c) => c.id === clipId);
        if (clip) {
          clipToMove = { ...clip, trackId: newTrackId, position: newPosition };
          return { ...track, clips: track.clips.filter((c) => c.id !== clipId) };
        }
        return track;
      });

      if (!clipToMove) return state;

      // Add the clip to the new track
      const updatedTracks = tracksWithoutClip.map((track) =>
        track.id === newTrackId
          ? { ...track, clips: [...track.clips, clipToMove!] }
          : track
      );

      return {
        timeline: { ...state.timeline, tracks: updatedTracks },
      };
    }),

  reset: () =>
    set({
      timeline: null,
      playhead: 0,
      isPlaying: false,
      zoom: 1,
      selectedClipId: null,
      selectedTrackId: null,
    }),
}));
