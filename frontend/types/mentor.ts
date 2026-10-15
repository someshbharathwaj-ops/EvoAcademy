export type IntentType =
  | "WHAT_IS"
  | "CAN_I_USE"
  | "HOW_TO"
  | "CODE_HELP"
  | "OUT_OF_SCOPE";

export type ConfidenceLevel = "HIGH" | "MEDIUM" | "LOW";

export type EvidenceSufficiency = "strong" | "partial" | "none";

export interface ResponseSection {
  title: string;
  content: string;
}

export interface GuardrailFinding {
  guardrail: string;
  severity: "info" | "warning" | "error";
  code: string;
  message: string;
  location?: string | null;
  recommended_action: string;
}

export interface CitationResponse {
  source_id: string;
  title?: string | null;
  authors: string[];
  year?: number | null;
  source_type?: string | null;
  url?: string | null;
  formatted_citation: string;
  confidence: number;
  chunk_id?: string | null;
  section?: string | null;
  relevant_text?: string | null;
  relevance_score?: number | null;
  page_start?: number | null;
  page_end?: number | null;
  page_start_printed?: number | null;
  page_end_printed?: number | null;
  page_start_pdf?: number | null;
  page_end_pdf?: number | null;
  printed_page?: number | null;
  pdf_page?: number | null;
  page_label?: string | null;
}

export interface ChatMessageInput {
  role: "user" | "assistant";
  content: string;
}

export interface Conversation {
  id: string;
  title: string;
  createdAt: string;
  updatedAt: string;
  messages: ChatMessage[];
}

export interface QueryRequest {
  query: string;
  conversation_id?: string;
  learner_id?: string;
  difficulty_level?: "beginner" | "intermediate" | "advanced";
  history?: ChatMessageInput[];
}

export interface QueryResponse {
  response_id: string;
  query_id: string;
  intent: IntentType;
  answer: string;
  sections: ResponseSection[];
  guidance: string[];
  citations: CitationResponse[];
  confidence: ConfidenceLevel;
  code?: string | null;
  warnings: string[];
  follow_up_question?: string | null;
  evidence_sufficiency: EvidenceSufficiency;
  guardrail_findings: GuardrailFinding[];
  is_mock: boolean;
}

export interface HealthResponse {
  status: string;
  service: string;
  version: string;
  environment: string;
}

export interface FeedbackRequest {
  query_id: string;
  helpful: boolean;
  rating: number;
  comments?: string;
  conversation_id?: string;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
  queryRequest?: QueryRequest;
  queryResponse?: QueryResponse;
  error?: string | null;
  isError?: boolean;
  errorType?: "model_unavailable" | "backend_unavailable" | "timeout" | "generic";
}
