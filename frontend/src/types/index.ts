export interface Student {
  id: number;
  email: string;
  full_name: string;
  created_at: string;
  is_active: boolean;
}

export interface Token {
  access_token: string;
  token_type: string;
  expires_at: string;
}

export interface FaceStatus {
  has_face_registered: boolean;
  registration_date: string | null;
}

export interface VerifyResult {
  verified: boolean;
  similarity: number;
  threshold: number;
  liveness_passed: boolean;
  message: string;
}

export interface Lecture {
  id: number;
  title: string;
  video_url: string;
}

export interface LectureAccessResult {
  access_granted: boolean;
  lecture_id: number;
  message: string;
  similarity: number | null;
}

export interface VerificationLog {
  id: number;
  similarity_score: number;
  is_verified: boolean;
  created_at: string;
}
