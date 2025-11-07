export interface Stream {
  id: number;
  platform: string;
  stream_id: string;
  title: string;
  channel_name: string;
  start_time: string;
  end_time?: string;
  duration?: number;
  thumbnail_url?: string;
  view_count?: number;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface StreamCreate {
  platform: string;
  stream_id: string;
  title: string;
  channel_name: string;
}

export interface StreamUpdate {
  status?: string;
  end_time?: string;
  duration?: number;
  view_count?: number;
}