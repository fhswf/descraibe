import React from 'react';

// Job-related types
export type JobStatus = 'idle' | 'created' | 'uploading' | 'running' | 'error' | 'complete';

export interface ProgressInfo {
  schema_version?: number;
  run_id?: string;
  step?: string;
  phase?: string;
  current?: number;
  total?: number;
  completed?: number;
  unit?: string;
  message?: string;
  status?: 'running' | 'cancelling' | 'cancelled';
  elapsed_seconds?: number;
  pipeline?: TrackingPipelineMetrics;
  workers?: { queued?: number; running?: number; completed?: number; failed?: number; limit?: number };
  current_task?: { id?: string; status?: string; current?: number; total?: number; unit?: string; frame_number?: number; person_id?: number };
}

export interface TrackingPipelineMetrics {
  queued_frames?: number;
  peak_queued_frames?: number;
  decoded_frames?: number;
  decode_seconds?: number;
  detector_preprocess_seconds?: number;
  tracked_frames?: number;
  bytetrack_seconds?: number;
  crop_write_seconds?: number;
  cpu_utilization_status?: string;
  cpu_utilization_samples?: number;
  cpu_utilization_average_pct?: number | null;
  cpu_utilization_latest_pct?: number | null;
  gpu_utilization_status?: string;
  gpu_utilization_samples?: number;
  gpu_utilization_average_pct?: number | null;
  gpu_utilization_latest_pct?: number | null;
  gpu_low_utilization_samples_pct?: number | null;
  rfdetr_waiting_batches?: number;
  rfdetr_waiting_frames?: number;
  rfdetr_peak_waiting_batches?: number;
  rfdetr_calls?: number;
  rfdetr_frames?: number;
  rfdetr_average_batch_size?: number;
  rfdetr_queue_wait_seconds?: number;
  rfdetr_inference_seconds?: number;
  rfdetr_lane_idle_seconds?: number;
  retinaface_waiting_batches?: number;
  retinaface_waiting_frames?: number;
  retinaface_peak_waiting_batches?: number;
  retinaface_calls?: number;
  retinaface_frames?: number;
  retinaface_average_batch_size?: number;
  retinaface_queue_wait_seconds?: number;
  retinaface_inference_seconds?: number;
  retinaface_lane_idle_seconds?: number;
}

export interface ProgressEntry extends ProgressInfo {
  msg: string;
  percent: number;
}

export interface JobData {
  job_id: string;
  status: JobStatus;
  original_video_filename?: string;
  video_path?: string;
  video_cache_key?: string;
  latest_progress?: ProgressInfo;
  created_at?: string;
  vad_result?: VADResult;
  transcription?: TranscriptionResult;
  slots?: Slot[];
  images?: Image[];
  persons?: Person[];
  gpt_results?: GPTResult[];
  gpt_records?: GPTRecord[];
  tts_result?: TTSResult;
  srt_texts?: Record<string, string>;
  // Additional fields from API responses
  video_stats?: unknown;
  pauses_count?: number;
  transcript_meta?: unknown;
  transcript_preview?: string;
  transcript_segments_count?: number;
  slots_count?: number;
  images_count?: number;
  persons_count?: number;
  persons_analyzed?: boolean;
  persons_version?: string;
  attribute_stage?: { ready: boolean; stale: boolean; version: string | null; error?: string };
  person_stages?: { tracking_interval_seconds?: number | null; similarity_threshold?: number | null; max_images?: number | null; tracking_ready: boolean; identities_ready: boolean; identities_stale: boolean; tracking_revision?: number | null; identity_revision?: number | null };
  unassigned_tracks_count?: number;
  gpt_records_broadcast?: unknown;
  gpt_records_directors?: unknown;
  final_mp4_path?: string;
  // Raw segments array used by VideoTimeline
  segments?: Array<{
    text?: string;
    start_s?: number;
    end_s?: number;
    index?: number;
  }>;
  [key: string]: unknown;
}

export interface VADResult {
  duration?: number;
  speech_chunks?: Array<[number, number]>;
}

export interface TranscriptionResult {
  text?: string;
  segments?: TranscriptionSegment[];
}

export interface TranscriptionSegment {
  start: number;
  end: number;
  text: string;
}

export interface Slot {
  id: number;
  start: number;
  end: number;
  slot?: number;
  start_s?: number;
  end_s?: number;
  person_id?: number;
  text?: string;
  image_path?: string;
  ad?: boolean;
}

export interface Image {
  path: string;
  timestamp: number;
  thumbnail?: string;
}

export interface Person {
  id: number;
  name?: string;
  embedding?: number[];
  face_path?: string;
}

export interface PersonData {
  person_id: number; name?: string; function?: string;
  track_ids?: number[];
  appearances?: Array<{ start_s: number; end_s: number }>;
  appearances_count: number; first_seen_ts: number; last_seen_ts: number;
  representative_crop?: string | null; representative_crop_id?: number | null;
  profile_crop_id?: number | null;
}

export interface PersonSimilarity {
  person_a: number;
  person_b: number;
  distance: number;
  metric: 'cosine';
  suggested: boolean;
}

export interface PersonTrack {
  excluded?: boolean;
  source_track_id?: number; is_split?: boolean;
  track_id: number; scene_id: number; person_id: number | null; original_person_id?: number | null;
  start_s: number; end_s: number; crop_count?: number;
  start_frame?: number | null; end_frame?: number | null;
  facemoe_observation_count?: number; review_observation_count: number;
  review_mode: 'facemoe' | 'retinaface' | 'fallback';
}

export interface PersonCrop {
  source_track_id?: number;
  crop_id: number; track_id: number; frame_number: number; timestamp_s: number;
  width: number; height: number; face_bbox: [number, number, number, number] | null;
  face_id: number | null; excluded: boolean;
  evidence_status: 'facemoe' | 'retinaface' | 'fallback';
}

export interface PersonReview {
  persons: PersonData[]; tracks?: PersonTrack[]; unassigned_tracks?: PersonTrack[];
  tracks_count?: number; unassigned_tracks_count?: number;
  person_similarities?: PersonSimilarity[];
  version: string; analysis_id: string; review_available: boolean; warning?: string;
  excluded_face_observations: number[];
  tracking_ready?: boolean; identities_ready?: boolean; identities_stale?: boolean;
}

export interface FaceReview {
  tracks: Array<PersonTrack & { observations: PersonCrop[]; quality_face_count: number; split_options: Array<{ before_frame: number; left_end_s: number; right_start_s: number }> }>;
  split_available: boolean; original_tracks_count: number;
  version: string; analysis_id: string; excluded_face_observations: number[]; identities_stale: boolean;
  tracking_metrics?: TrackingPipelineMetrics;
  rfdetr_batch_size?: number;
  cpu_workers?: number;
}

export type TrackingChange = { action: 'split'; track_id: number; before_frame: number } | { action: 'undo_split'; source_track_id: number };

export type TrackChange = { track_id: number } & (
  { action: 'assign'; person_id: number } | { action: 'unassign' } | { action: 'create_person' }
);

export interface GPTResult {
  id: string;
  slot_id: number;
  text: string;
  ad: boolean;
  voice?: string;
}

export interface TTSResult {
  audio_path?: string;
  duration?: number;
}

export interface ProgressData {
  [step: string]: ProgressEntry | null;
}

// Saved job metadata
export interface SavedJobMeta {
  name: string;
  status: JobStatus | null;
  progressPercent: number | null;
  progressMessage: string | null;
  updatedAt?: string;
}

// Auth state
export interface AuthState {
  loading: boolean;
  enabled: boolean;
  authenticated: boolean;
  user: User | null;
}

export interface User {
  id: string;
  email: string;
  name?: string;
  picture?: string;
  sub?: string;
}

// Config params types
export interface GPTParams {
  system_prompt: string;
  user_prompt: string;
  ad_rules: string;
  few_shots: string;
  model: string;
  temperature: number;
  max_tokens: number;
  detail: 'low' | 'high';
  cut: 'broadcast' | 'cinema';
  syllables_per_second: number;
  person_guidance_enabled: boolean;
}

export interface VADParams {
  threshold: number;
  min_speech_duration_ms: number;
  min_silence_duration_ms: number;
  min_pause_duration_s: number;
}

export interface TranscribeParams {
  model_size: string;
  language: string;
  use_silero_gate: boolean;
  /** Legacy saved setting migrated to use_silero_gate when loaded. */
  use_fw_vad?: boolean;
}

export interface SlotsParams {
  min_slot_s: number;
  pad_in_s: number;
  pad_out_s: number;
  filter_whisper: boolean;
}

export interface TTSParams {
  apiKey: string;
  model: string;
  voice: string;
  duckingVolume: string;
}

export interface ImagesParams {
  threshold: number;
  blur_threshold: number;
  min_scene_length: number;
  short_scene_s: number;
}

// Upload types
export interface UploadProgress {
  percent: number;
  chunkIndex: number;
  totalChunks: number;
  uploadedBytes: number;
  totalBytes: number;
}

export interface UploadOptions {
  jobId: string;
  file: File;
  onProgress?: (_progress: UploadProgress) => void;
}

// SSE event types
export interface SSEEvent {
  event: string;
  data: Record<string, unknown>;
  job_id?: string;
  step?: string;
  message?: string;
  progress?: ProgressInfo;
}

// Video cache
export type CacheStatus = 'idle' | 'loading' | 'network' | 'opfs';

export interface CachedVideoResult {
  videoUrl: string | null;
  cacheStatus: CacheStatus;
}

// Theme
export type ThemeMode = 'system' | 'light' | 'dark';

export interface PersonParams {
  tracking_interval_seconds: number;
  similarity_threshold: number;
  max_images: number;
}

// Job Context Value
export interface JobContextValue {
  jobId: string | null;
  setJobId: (_id: string | null) => void;
  savedJobIds: string[];
  savedJobMeta: Record<string, SavedJobMeta>;
  selectJob: (_id: string) => void;
  removeSavedJobId: (_id: string) => void;
  updateSavedJobMeta: (_id: string, _meta: Partial<SavedJobMeta>) => void;
  jobData: JobData | null;
  sseConnected: boolean;
  gptRecords: GPTRecord[];
  setGptRecords: React.Dispatch<React.SetStateAction<GPTRecord[]>>;
  currentStep: number;
  setCurrentStep: (_step: number) => void;
  doneSteps: Set<number>;
  markStepDone: (_step: number) => void;
  progressData: ProgressData;
  setProgressData: React.Dispatch<React.SetStateAction<ProgressData>>;
  focusedSlot: number | null;
  setFocusedSlot: (_id: number | null) => void;
  createJob: () => Promise<string | null>;
  fetchJobData: (_jobId: string, _preserveStep?: boolean) => Promise<void>;
  srtTexts: Record<string, string>;
  setSrtTexts: React.Dispatch<React.SetStateAction<Record<string, string>>>;
  isSavingSrt: boolean;
  handleSaveSrtTexts: () => Promise<void>;
  handleUpdateSlotTiming: (_slotId: number, _start: number, _end: number) => Promise<void>;
  isConfigModalOpen: boolean;
  setIsConfigModalOpen: (_open: boolean) => void;
  gptParams: GPTParams;
  setGptParams: React.Dispatch<React.SetStateAction<GPTParams>>;
  availableModels: string[];
  setAvailableModels: React.Dispatch<React.SetStateAction<string[]>>;
  vadParams: VADParams;
  setVadParams: React.Dispatch<React.SetStateAction<VADParams>>;
  transcribeParams: TranscribeParams;
  setTranscribeParams: React.Dispatch<React.SetStateAction<TranscribeParams>>;
  slotsParams: SlotsParams;
  setSlotsParams: React.Dispatch<React.SetStateAction<SlotsParams>>;
  ttsParams: TTSParams;
  setTtsParams: React.Dispatch<React.SetStateAction<TTSParams>>;
  personParams: PersonParams;
  setPersonParams: React.Dispatch<React.SetStateAction<PersonParams>>;
  imagesParams: ImagesParams;
  setImagesParams: React.Dispatch<React.SetStateAction<ImagesParams>>;
  handleRunVAD: () => Promise<void>;
  handleRunTranscribe: () => Promise<void>;
  handleRunSlots: () => Promise<void>;
  handleRunImages: () => Promise<void>;
  handleRunPersons: () => Promise<void>;
  handleRunAttributes: () => Promise<void>;
  handleRunTracking: () => Promise<void>;
  handleRunGPT: () => Promise<void>;
  handleUpdateGPTRecord: (_recordId: string, _updates: Partial<GPTRecord>) => void;
  handleRunTTS: () => Promise<void>;
  runAllSteps: () => void;
  isRunAllActive: boolean;
  stopRunAll: () => void;
  authState: AuthState;
  login: () => void;
  logout: () => Promise<void>;
  refreshAuthState: () => Promise<void>;
}

export interface GPTRecord {
  id: string;
  slot_id: number;
  text: string;
  ad: boolean;
  voice?: string;
  // Additional properties from API responses
  slot?: number;
  start_s?: number;
  end_s?: number;
  duration_s?: number;
  // Status properties
  skipped?: boolean;
  ok?: boolean;
  error?: { message?: string };
  reason?: string;
  // Syllable information
  syllable_limit?: number;
  syllables_original?: number;
  syllables_final?: number;
  // Original text for director's cut
  original_text?: string;
}
