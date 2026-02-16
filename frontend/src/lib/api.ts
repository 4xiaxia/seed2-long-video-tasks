import axios, { AxiosInstance, AxiosError, InternalAxiosRequestConfig } from 'axios';
import type {
  User,
  Project,
  Video,
  VideoAnalysis,
  Script,
  Asset,
  Generation,
  Composition,
  ExportJob,
  ExportProfile,
  ApiResponse,
  PaginatedResponse,
  LoginCredentials,
  RegisterCredentials,
  AuthTokens,
} from '@/types';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: `${API_URL}/api/v1`,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    this.setupInterceptors();
  }

  private setupInterceptors() {
    // Request interceptor to add auth token
    this.client.interceptors.request.use(
      (config: InternalAxiosRequestConfig) => {
        const token = this.getAccessToken();
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor to handle token refresh
    this.client.interceptors.response.use(
      (response) => response,
      async (error: AxiosError) => {
        const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean };

        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true;

          try {
            const refreshToken = this.getRefreshToken();
            if (refreshToken) {
              const { data } = await axios.post<ApiResponse<AuthTokens>>(
                `${API_URL}/api/v1/auth/refresh`,
                { refreshToken }
              );

              this.setTokens(data.data.accessToken, data.data.refreshToken);
              originalRequest.headers.Authorization = `Bearer ${data.data.accessToken}`;

              return this.client(originalRequest);
            }
          } catch (refreshError) {
            this.clearTokens();
            if (typeof window !== 'undefined') {
              window.location.href = '/login';
            }
            return Promise.reject(refreshError);
          }
        }

        return Promise.reject(error);
      }
    );
  }

  private getAccessToken(): string | null {
    if (typeof window === 'undefined') return null;
    return localStorage.getItem('accessToken');
  }

  private getRefreshToken(): string | null {
    if (typeof window === 'undefined') return null;
    return localStorage.getItem('refreshToken');
  }

  private setTokens(accessToken: string, refreshToken: string) {
    if (typeof window === 'undefined') return;
    localStorage.setItem('accessToken', accessToken);
    localStorage.setItem('refreshToken', refreshToken);
  }

  private clearTokens() {
    if (typeof window === 'undefined') return;
    localStorage.removeItem('accessToken');
    localStorage.removeItem('refreshToken');
  }

  // Auth endpoints
  async login(credentials: LoginCredentials): Promise<{ user: User; tokens: AuthTokens }> {
    const { data } = await this.client.post<ApiResponse<{ user: User; tokens: AuthTokens }>>(
      '/auth/login',
      credentials
    );
    this.setTokens(data.data.tokens.accessToken, data.data.tokens.refreshToken);
    return data.data;
  }

  async register(credentials: RegisterCredentials): Promise<{ user: User; tokens: AuthTokens }> {
    const { data } = await this.client.post<ApiResponse<{ user: User; tokens: AuthTokens }>>(
      '/auth/register',
      credentials
    );
    this.setTokens(data.data.tokens.accessToken, data.data.tokens.refreshToken);
    return data.data;
  }

  async logout(): Promise<void> {
    try {
      await this.client.post('/auth/logout');
    } finally {
      this.clearTokens();
    }
  }

  async getCurrentUser(): Promise<User> {
    const { data } = await this.client.get<ApiResponse<User>>('/auth/me');
    return data.data;
  }

  // Project endpoints
  async getProjects(page = 1, pageSize = 20): Promise<PaginatedResponse<Project>> {
    const { data } = await this.client.get<PaginatedResponse<Project>>('/projects', {
      params: { page, pageSize },
    });
    return data;
  }

  async getProject(id: string): Promise<Project> {
    const { data } = await this.client.get<ApiResponse<Project>>(`/projects/${id}`);
    return data.data;
  }

  async createProject(projectData: {
    name: string;
    description?: string;
  }): Promise<Project> {
    const { data } = await this.client.post<ApiResponse<Project>>('/projects', projectData);
    return data.data;
  }

  async updateProject(
    id: string,
    projectData: Partial<{ name: string; description: string }>
  ): Promise<Project> {
    const { data } = await this.client.patch<ApiResponse<Project>>(
      `/projects/${id}`,
      projectData
    );
    return data.data;
  }

  async deleteProject(id: string): Promise<void> {
    await this.client.delete(`/projects/${id}`);
  }

  // Video endpoints
  async uploadVideo(projectId: string, file: File, onProgress?: (progress: number) => void): Promise<Video> {
    const formData = new FormData();
    formData.append('video', file);

    const { data } = await this.client.post<ApiResponse<Video>>(
      `/projects/${projectId}/videos`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          if (progressEvent.total && onProgress) {
            const progress = (progressEvent.loaded / progressEvent.total) * 100;
            onProgress(progress);
          }
        },
      }
    );
    return data.data;
  }

  async getVideo(projectId: string, videoId: string): Promise<Video> {
    const { data } = await this.client.get<ApiResponse<Video>>(
      `/projects/${projectId}/videos/${videoId}`
    );
    return data.data;
  }

  async deleteVideo(projectId: string, videoId: string): Promise<void> {
    await this.client.delete(`/projects/${projectId}/videos/${videoId}`);
  }

  // Video Analysis endpoints
  async getVideoAnalysis(projectId: string, videoId: string): Promise<VideoAnalysis> {
    const { data } = await this.client.get<ApiResponse<VideoAnalysis>>(
      `/projects/${projectId}/videos/${videoId}/analysis`
    );
    return data.data;
  }

  async triggerVideoAnalysis(projectId: string, videoId: string): Promise<VideoAnalysis> {
    const { data } = await this.client.post<ApiResponse<VideoAnalysis>>(
      `/projects/${projectId}/videos/${videoId}/analyze`
    );
    return data.data;
  }

  // Script endpoints
  async getScripts(projectId: string): Promise<Script[]> {
    const { data } = await this.client.get<ApiResponse<Script[]>>(
      `/projects/${projectId}/scripts`
    );
    return data.data;
  }

  async getScript(projectId: string, scriptId: string): Promise<Script> {
    const { data } = await this.client.get<ApiResponse<Script>>(
      `/projects/${projectId}/scripts/${scriptId}`
    );
    return data.data;
  }

  async generateScript(
    projectId: string,
    options: {
      platform: string;
      targetDuration: number;
      tone: string;
      structure: string;
    }
  ): Promise<Script> {
    const { data } = await this.client.post<ApiResponse<Script>>(
      `/projects/${projectId}/scripts`,
      options
    );
    return data.data;
  }

  async updateScript(
    projectId: string,
    scriptId: string,
    scriptData: Partial<Script>
  ): Promise<Script> {
    const { data } = await this.client.patch<ApiResponse<Script>>(
      `/projects/${projectId}/scripts/${scriptId}`,
      scriptData
    );
    return data.data;
  }

  async deleteScript(projectId: string, scriptId: string): Promise<void> {
    await this.client.delete(`/projects/${projectId}/scripts/${scriptId}`);
  }

  // Asset endpoints
  async getAssets(projectId: string): Promise<Asset[]> {
    const { data } = await this.client.get<ApiResponse<Asset[]>>(
      `/projects/${projectId}/assets`
    );
    return data.data;
  }

  async uploadAsset(projectId: string, file: File, type: string): Promise<Asset> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('type', type);

    const { data } = await this.client.post<ApiResponse<Asset>>(
      `/projects/${projectId}/assets`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );
    return data.data;
  }

  async deleteAsset(projectId: string, assetId: string): Promise<void> {
    await this.client.delete(`/projects/${projectId}/assets/${assetId}`);
  }

  // Generation endpoints
  async generateComposition(projectId: string, scriptId: string): Promise<Generation> {
    const { data } = await this.client.post<ApiResponse<Generation>>(
      `/projects/${projectId}/generate`,
      { scriptId }
    );
    return data.data;
  }

  async getGeneration(projectId: string, generationId: string): Promise<Generation> {
    const { data } = await this.client.get<ApiResponse<Generation>>(
      `/projects/${projectId}/generations/${generationId}`
    );
    return data.data;
  }

  // Composition endpoints
  async getComposition(projectId: string, compositionId: string): Promise<Composition> {
    const { data } = await this.client.get<ApiResponse<Composition>>(
      `/projects/${projectId}/compositions/${compositionId}`
    );
    return data.data;
  }

  async updateComposition(
    projectId: string,
    compositionId: string,
    compositionData: Partial<Composition>
  ): Promise<Composition> {
    const { data } = await this.client.patch<ApiResponse<Composition>>(
      `/projects/${projectId}/compositions/${compositionId}`,
      compositionData
    );
    return data.data;
  }

  // Export endpoints
  async getExportProfiles(): Promise<ExportProfile[]> {
    const { data } = await this.client.get<ApiResponse<ExportProfile[]>>('/export/profiles');
    return data.data;
  }

  async createExportJob(
    projectId: string,
    compositionId: string,
    profileId: string
  ): Promise<ExportJob> {
    const { data } = await this.client.post<ApiResponse<ExportJob>>(
      `/projects/${projectId}/compositions/${compositionId}/export`,
      { profileId }
    );
    return data.data;
  }

  async getExportJob(projectId: string, exportJobId: string): Promise<ExportJob> {
    const { data } = await this.client.get<ApiResponse<ExportJob>>(
      `/projects/${projectId}/exports/${exportJobId}`
    );
    return data.data;
  }

  async getExportJobs(projectId: string): Promise<ExportJob[]> {
    const { data } = await this.client.get<ApiResponse<ExportJob[]>>(
      `/projects/${projectId}/exports`
    );
    return data.data;
  }
}

export const api = new ApiClient();
export default api;
