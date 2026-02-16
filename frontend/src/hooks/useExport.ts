import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';

export function useExportProfiles() {
  const { data, isLoading, error } = useQuery({
    queryKey: ['export-profiles'],
    queryFn: () => api.getExportProfiles(),
  });

  return {
    profiles: data || [],
    isLoading,
    error,
  };
}

export function useExport(projectId: string, compositionId?: string) {
  const queryClient = useQueryClient();

  const { data: exportJobs, isLoading } = useQuery({
    queryKey: ['projects', projectId, 'exports'],
    queryFn: () => api.getExportJobs(projectId),
    enabled: !!projectId,
  });

  const createExportMutation = useMutation({
    mutationFn: ({ profileId }: { profileId: string }) =>
      api.createExportJob(projectId, compositionId!, profileId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['projects', projectId, 'exports'] });
    },
  });

  return {
    exportJobs: exportJobs || [],
    isLoading,
    createExport: createExportMutation.mutateAsync,
    isExporting: createExportMutation.isPending,
  };
}

export function useExportJob(projectId: string, exportJobId?: string) {
  const { data, isLoading } = useQuery({
    queryKey: ['projects', projectId, 'exports', exportJobId],
    queryFn: () => api.getExportJob(projectId, exportJobId!),
    enabled: !!projectId && !!exportJobId,
    refetchInterval: (data) => {
      if (data?.status === 'PROCESSING' || data?.status === 'QUEUED') {
        return 2000; // Poll every 2 seconds while processing
      }
      return false; // Don't poll if completed or failed
    },
  });

  return {
    exportJob: data,
    isLoading,
  };
}
