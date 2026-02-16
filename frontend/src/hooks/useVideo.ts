import { useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';

export function useVideo(projectId: string, videoId?: string) {
  const queryClient = useQueryClient();
  const [uploadProgress, setUploadProgress] = useState(0);

  const { data: video, isLoading } = useQuery({
    queryKey: ['projects', projectId, 'videos', videoId],
    queryFn: () => api.getVideo(projectId, videoId!),
    enabled: !!videoId,
  });

  const uploadMutation = useMutation({
    mutationFn: (file: File) => api.uploadVideo(projectId, file, setUploadProgress),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['projects', projectId] });
      setUploadProgress(0);
    },
    onError: () => {
      setUploadProgress(0);
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (videoId: string) => api.deleteVideo(projectId, videoId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['projects', projectId] });
    },
  });

  return {
    video,
    isLoading,
    uploadProgress,
    uploadVideo: uploadMutation.mutateAsync,
    deleteVideo: deleteMutation.mutateAsync,
    isUploading: uploadMutation.isPending,
  };
}

export function useVideoAnalysis(projectId: string, videoId: string) {
  const queryClient = useQueryClient();

  const { data: analysis, isLoading } = useQuery({
    queryKey: ['projects', projectId, 'videos', videoId, 'analysis'],
    queryFn: () => api.getVideoAnalysis(projectId, videoId),
    enabled: !!projectId && !!videoId,
  });

  const triggerAnalysisMutation = useMutation({
    mutationFn: () => api.triggerVideoAnalysis(projectId, videoId),
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ['projects', projectId, 'videos', videoId, 'analysis'],
      });
    },
  });

  return {
    analysis,
    isLoading,
    triggerAnalysis: triggerAnalysisMutation.mutateAsync,
    isAnalyzing: triggerAnalysisMutation.isPending,
  };
}
