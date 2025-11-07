export interface Clip {
  id: number;
  stream_id: number;
  start_time: number;
  end_time: number;
  duration: number;
  score: number;
  thumbnail_url?: string;
  clip_url?: string;
  caption_url?: string;
  tags: string[];
  is_approved?: boolean;
  created_at: string;
  updated_at: string;
}

export interface ClipCreate {
  stream_id: number;
  start_time: number;
  end_time: number;
  tags?: string[];
}

export interface ClipUpdate {
  thumbnail_url?: string;
  clip_url?: string;
  caption_url?: string;
  tags?: string[];
  is_approved?: boolean;
}