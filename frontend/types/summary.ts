export interface Summary {
  id: number;
  stream_id: number;
  summary_text: string;
  timeline: TimelineEvent[];
  created_at: string;
  updated_at: string;
}

export interface TimelineEvent {
  timestamp: number;
  description: string;
  type: string;
}

export interface SummaryCreate {
  summary_text: string;
  timeline?: TimelineEvent[];
}