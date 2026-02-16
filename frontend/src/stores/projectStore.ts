import { create } from 'zustand';
import type { Project, Video, VideoAnalysis, Script } from '@/types';

interface ProjectState {
  currentProject: Project | null;
  currentVideo: Video | null;
  currentAnalysis: VideoAnalysis | null;
  currentScripts: Script[];
  isLoading: boolean;

  setCurrentProject: (project: Project | null) => void;
  setCurrentVideo: (video: Video | null) => void;
  setCurrentAnalysis: (analysis: VideoAnalysis | null) => void;
  setCurrentScripts: (scripts: Script[]) => void;
  setLoading: (isLoading: boolean) => void;
  updateProject: (updates: Partial<Project>) => void;
  updateVideo: (updates: Partial<Video>) => void;
  addScript: (script: Script) => void;
  updateScript: (scriptId: string, updates: Partial<Script>) => void;
  removeScript: (scriptId: string) => void;
  reset: () => void;
}

export const useProjectStore = create<ProjectState>((set) => ({
  currentProject: null,
  currentVideo: null,
  currentAnalysis: null,
  currentScripts: [],
  isLoading: false,

  setCurrentProject: (project) => set({ currentProject: project }),

  setCurrentVideo: (video) => set({ currentVideo: video }),

  setCurrentAnalysis: (analysis) => set({ currentAnalysis: analysis }),

  setCurrentScripts: (scripts) => set({ currentScripts: scripts }),

  setLoading: (isLoading) => set({ isLoading }),

  updateProject: (updates) =>
    set((state) => ({
      currentProject: state.currentProject
        ? { ...state.currentProject, ...updates }
        : null,
    })),

  updateVideo: (updates) =>
    set((state) => ({
      currentVideo: state.currentVideo ? { ...state.currentVideo, ...updates } : null,
    })),

  addScript: (script) =>
    set((state) => ({
      currentScripts: [...state.currentScripts, script],
    })),

  updateScript: (scriptId, updates) =>
    set((state) => ({
      currentScripts: state.currentScripts.map((script) =>
        script.id === scriptId ? { ...script, ...updates } : script
      ),
    })),

  removeScript: (scriptId) =>
    set((state) => ({
      currentScripts: state.currentScripts.filter((script) => script.id !== scriptId),
    })),

  reset: () =>
    set({
      currentProject: null,
      currentVideo: null,
      currentAnalysis: null,
      currentScripts: [],
      isLoading: false,
    }),
}));
