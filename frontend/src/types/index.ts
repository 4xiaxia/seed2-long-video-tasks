// User Types
export interface User {
  id: string;
  email: string;
  name: string;
  avatar?: string;
  createdAt: string;
  updatedAt: string;
}

export interface AuthTokens {
  accessToken: string;
  refreshToken: string;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterCredentials {
  email: string;
  password: string;
  name: string;
}

// Project Types
export interface Project {
  id: string;
  userId: string;
  name: string;
  description?: string;
  status: ProjectStatus;
  videoId?: string;
  video?: Video;
  createdAt: string;
  updatedAt: string;
}

export enum ProjectStatus {
  CREATED = 'CREATED',
  UPLOADING = 'UPLOADING',
  PROCESSING = 'PROCESSING',
  ANALYZING = 'ANALYZING',
  READY = 'READY',
  FAILED = 'FAILED',
}

// Video Types
export interface Video {
  id: string;
  projectId: string;
  filename: string;
  originalFilename: string;
  mimeType: string;
  size: number;
  duration: number;
  width: number;
  height: number;
  fps: number;
  bitrate: number;
  codec: string;
  url: string;
  thumbnailUrl?: string;
  status: VideoStatus;
  uploadProgress?: number;
  processingProgress?: number;
  createdAt: string;
  updatedAt: string;
}

export enum VideoStatus {
  UPLOADING = 'UPLOADING',
  PROCESSING = 'PROCESSING',
  READY = 'READY',
  FAILED = 'FAILED',
}

// Video Analysis Types
export interface VideoAnalysis {
  id: string;
  videoId: string;
  status: AnalysisStatus;
  scenes: Scene[];
  keyMoments: KeyMoment[];
  transcript?: Transcript;
  audioAnalysis?: AudioAnalysis;
  visualAnalysis?: VisualAnalysis;
  metadata: Record<string, any>;
  createdAt: string;
  updatedAt: string;
}

export enum AnalysisStatus {
  PENDING = 'PENDING',
  PROCESSING = 'PROCESSING',
  COMPLETED = 'COMPLETED',
  FAILED = 'FAILED',
}

export interface Scene {
  id: string;
  startTime: number;
  endTime: number;
  duration: number;
  type: SceneType;
  description?: string;
  thumbnailUrl?: string;
  confidence: number;
  tags: string[];
}

export enum SceneType {
  ACTION = 'ACTION',
  DIALOGUE = 'DIALOGUE',
  TRANSITION = 'TRANSITION',
  ESTABLISHING = 'ESTABLISHING',
  CLIMAX = 'CLIMAX',
  OTHER = 'OTHER',
}

export interface KeyMoment {
  id: string;
  timestamp: number;
  type: MomentType;
  description: string;
  importance: number;
  thumbnailUrl?: string;
  tags: string[];
}

export enum MomentType {
  PEAK_ACTION = 'PEAK_ACTION',
  EMOTIONAL_HIGH = 'EMOTIONAL_HIGH',
  FUNNY_MOMENT = 'FUNNY_MOMENT',
  KEY_INFORMATION = 'KEY_INFORMATION',
  VISUAL_HIGHLIGHT = 'VISUAL_HIGHLIGHT',
  QUOTE = 'QUOTE',
}

export interface Transcript {
  segments: TranscriptSegment[];
  fullText: string;
  language: string;
}

export interface TranscriptSegment {
  id: string;
  startTime: number;
  endTime: number;
  text: string;
  confidence: number;
  speaker?: string;
}

export interface AudioAnalysis {
  averageVolume: number;
  peakVolume: number;
  silentSegments: TimeRange[];
  musicSegments: TimeRange[];
  speechSegments: TimeRange[];
}

export interface VisualAnalysis {
  averageBrightness: number;
  colorPalette: string[];
  dominantColors: string[];
  faces: FaceDetection[];
  objects: ObjectDetection[];
}

export interface FaceDetection {
  timestamp: number;
  boundingBox: BoundingBox;
  confidence: number;
  emotions?: Record<string, number>;
}

export interface ObjectDetection {
  timestamp: number;
  label: string;
  confidence: number;
  boundingBox: BoundingBox;
}

export interface BoundingBox {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface TimeRange {
  startTime: number;
  endTime: number;
}

// Script Types
export interface Script {
  id: string;
  projectId: string;
  title: string;
  hookId?: string;
  hook?: Hook;
  body: string;
  targetDuration: number;
  platform: Platform;
  tone: ScriptTone;
  structure: ScriptStructure;
  status: ScriptStatus;
  version: number;
  metadata: Record<string, any>;
  createdAt: string;
  updatedAt: string;
}

export enum Platform {
  TIKTOK = 'TIKTOK',
  INSTAGRAM = 'INSTAGRAM',
  YOUTUBE_SHORTS = 'YOUTUBE_SHORTS',
  TWITTER = 'TWITTER',
}

export enum ScriptTone {
  CASUAL = 'CASUAL',
  PROFESSIONAL = 'PROFESSIONAL',
  HUMOROUS = 'HUMOROUS',
  DRAMATIC = 'DRAMATIC',
  EDUCATIONAL = 'EDUCATIONAL',
}

export enum ScriptStructure {
  HOOK_BODY_CTA = 'HOOK_BODY_CTA',
  PROBLEM_SOLUTION = 'PROBLEM_SOLUTION',
  BEFORE_AFTER = 'BEFORE_AFTER',
  LIST = 'LIST',
  STORY = 'STORY',
}

export enum ScriptStatus {
  GENERATING = 'GENERATING',
  READY = 'READY',
  APPROVED = 'APPROVED',
  FAILED = 'FAILED',
}

export interface Hook {
  id: string;
  scriptId: string;
  text: string;
  type: HookType;
  score: number;
  variations: HookVariation[];
  selectedVariationId?: string;
}

export enum HookType {
  QUESTION = 'QUESTION',
  STATEMENT = 'STATEMENT',
  STATISTIC = 'STATISTIC',
  CHALLENGE = 'CHALLENGE',
  MYSTERY = 'MYSTERY',
}

export interface HookVariation {
  id: string;
  text: string;
  type: HookType;
  score: number;
}

// Asset Types
export interface Asset {
  id: string;
  projectId: string;
  type: AssetType;
  name: string;
  url: string;
  thumbnailUrl?: string;
  duration?: number;
  metadata: Record<string, any>;
  createdAt: string;
}

export enum AssetType {
  VIDEO_CLIP = 'VIDEO_CLIP',
  IMAGE = 'IMAGE',
  AUDIO = 'AUDIO',
  TEXT = 'TEXT',
  EFFECT = 'EFFECT',
}

// Generation Types
export interface Generation {
  id: string;
  projectId: string;
  scriptId: string;
  compositionId?: string;
  status: GenerationStatus;
  progress: number;
  error?: string;
  startedAt: string;
  completedAt?: string;
}

export enum GenerationStatus {
  QUEUED = 'QUEUED',
  PROCESSING = 'PROCESSING',
  COMPLETED = 'COMPLETED',
  FAILED = 'FAILED',
}

// Composition Types
export interface Composition {
  id: string;
  projectId: string;
  scriptId: string;
  timeline: Timeline;
  settings: CompositionSettings;
  status: CompositionStatus;
  createdAt: string;
  updatedAt: string;
}

export enum CompositionStatus {
  DRAFT = 'DRAFT',
  READY = 'READY',
  EXPORTING = 'EXPORTING',
}

export interface CompositionSettings {
  width: number;
  height: number;
  fps: number;
  duration: number;
  backgroundColor: string;
}

// Timeline Types
export interface Timeline {
  id: string;
  compositionId: string;
  tracks: Track[];
  duration: number;
  playhead: number;
  zoom: number;
  createdAt: string;
  updatedAt: string;
}

export interface Track {
  id: string;
  timelineId: string;
  type: TrackType;
  name: string;
  order: number;
  clips: Clip[];
  locked: boolean;
  visible: boolean;
  muted?: boolean;
  volume?: number;
}

export enum TrackType {
  VIDEO = 'VIDEO',
  AUDIO = 'AUDIO',
  TEXT = 'TEXT',
  IMAGE = 'IMAGE',
  OVERLAY = 'OVERLAY',
}

export interface Clip {
  id: string;
  trackId: string;
  assetId: string;
  asset?: Asset;
  startTime: number;
  endTime: number;
  duration: number;
  trimStart: number;
  trimEnd: number;
  position: number;
  effects: Effect[];
  transitions: Transition[];
  metadata: Record<string, any>;
}

export interface Effect {
  id: string;
  type: EffectType;
  name: string;
  enabled: boolean;
  parameters: Record<string, any>;
}

export enum EffectType {
  BLUR = 'BLUR',
  BRIGHTNESS = 'BRIGHTNESS',
  CONTRAST = 'CONTRAST',
  SATURATION = 'SATURATION',
  SPEED = 'SPEED',
  ZOOM = 'ZOOM',
  CROP = 'CROP',
  FILTER = 'FILTER',
}

export interface Transition {
  id: string;
  type: TransitionType;
  duration: number;
  parameters: Record<string, any>;
}

export enum TransitionType {
  FADE = 'FADE',
  DISSOLVE = 'DISSOLVE',
  WIPE = 'WIPE',
  SLIDE = 'SLIDE',
  ZOOM = 'ZOOM',
}

// Export Types
export interface ExportJob {
  id: string;
  compositionId: string;
  profileId: string;
  profile?: ExportProfile;
  status: ExportStatus;
  progress: number;
  outputUrl?: string;
  fileSize?: number;
  error?: string;
  startedAt: string;
  completedAt?: string;
}

export enum ExportStatus {
  QUEUED = 'QUEUED',
  PROCESSING = 'PROCESSING',
  COMPLETED = 'COMPLETED',
  FAILED = 'FAILED',
}

export interface ExportProfile {
  id: string;
  name: string;
  platform: Platform;
  preset: ExportPreset;
  settings: ExportSettings;
  isDefault: boolean;
}

export enum ExportPreset {
  TIKTOK_1080P = 'TIKTOK_1080P',
  INSTAGRAM_REELS = 'INSTAGRAM_REELS',
  YOUTUBE_SHORTS = 'YOUTUBE_SHORTS',
  TWITTER_VIDEO = 'TWITTER_VIDEO',
  CUSTOM = 'CUSTOM',
}

export interface ExportSettings {
  width: number;
  height: number;
  fps: number;
  bitrate: number;
  codec: string;
  format: string;
  quality: ExportQuality;
}

export enum ExportQuality {
  LOW = 'LOW',
  MEDIUM = 'MEDIUM',
  HIGH = 'HIGH',
  ULTRA = 'ULTRA',
}

// API Response Types
export interface ApiResponse<T> {
  data: T;
  message?: string;
  success: boolean;
}

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}

export interface ApiError {
  message: string;
  code: string;
  details?: Record<string, any>;
}

// WebSocket Event Types
export enum WebSocketEventType {
  UPLOAD_PROGRESS = 'UPLOAD_PROGRESS',
  PROCESSING_PROGRESS = 'PROCESSING_PROGRESS',
  ANALYSIS_PROGRESS = 'ANALYSIS_PROGRESS',
  GENERATION_PROGRESS = 'GENERATION_PROGRESS',
  EXPORT_PROGRESS = 'EXPORT_PROGRESS',
  PROJECT_UPDATED = 'PROJECT_UPDATED',
  ERROR = 'ERROR',
}

export interface WebSocketEvent<T = any> {
  type: WebSocketEventType;
  payload: T;
  timestamp: string;
}

export interface UploadProgressEvent {
  projectId: string;
  videoId: string;
  progress: number;
  bytesUploaded: number;
  totalBytes: number;
}

export interface ProcessingProgressEvent {
  projectId: string;
  videoId: string;
  progress: number;
  stage: string;
  message?: string;
}

export interface AnalysisProgressEvent {
  projectId: string;
  analysisId: string;
  progress: number;
  stage: string;
  message?: string;
}

export interface GenerationProgressEvent {
  projectId: string;
  generationId: string;
  progress: number;
  stage: string;
  message?: string;
}

export interface ExportProgressEvent {
  projectId: string;
  exportJobId: string;
  progress: number;
  stage: string;
  message?: string;
}
