export type User = {
  id: number;
  email: string;
  full_name: string;
  role: "student" | "admin";
  created_at: string;
};

export type TokenResponse = {
  access_token: string;
  token_type: string;
  user: User;
};

export type Resource = {
  id: number;
  title: string;
  subject: string;
  original_filename: string;
  status: string;
  chunk_count: number;
  created_at: string;
};

export type Source = {
  chunk_id: number;
  resource_id: number;
  title: string;
  subject: string;
  topic: string;
  page_number: number | null;
  score: number;
  preview: string;
};

export type ProgressItem = {
  topic: string;
  completion_percent: number;
  confidence_score: number;
  questions_asked: number;
  weak_score: number;
  updated_at: string;
};

export type Dashboard = {
  readiness_score: number;
  completed_topics: number;
  total_topics: number;
  weak_topics: ProgressItem[];
  progress: ProgressItem[];
  recent_resources: Resource[];
};

export type ChatResponse = {
  answer: string;
  sources: Source[];
  grounded: boolean;
};

export type InterviewTurn = {
  session_id: number;
  question: string;
  feedback: string;
  score: number;
  status: string;
};
