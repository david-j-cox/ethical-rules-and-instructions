// --- Type definitions ---

export interface SessionResponse {
  session_id: number;
  participant_code: string;
  study_key: string;
  session_status: string;
  current_step: string;
  started_at: string;
  study_version: string | null;
}

export interface StudyConfig {
  study_key: string;
  title: string;
  version: string;
  description: string;
  consent_text: string;
  consent_version: string;
  eligibility_criteria: Record<string, string>;
  instructions: string;
  comprehension_questions: ComprehensionQuestion[];
  practice_config: PracticeConfig | null;
  blocks_config: BlockConfig[];
  condition_assignment_rules: Record<string, unknown>;
  questionnaires: QuestionnaireConfig[];
  completion_message: string;
  metadata: Record<string, unknown>;
}

export interface ComprehensionQuestion {
  question: string;
  options: string[];
  correct_answer: string;
}

export interface PracticeConfig {
  num_trials: number;
  trials: TrialConfig[];
}

export interface BlockConfig {
  block_number: number;
  label: string;
  trials: TrialConfig[];
}

export interface TrialConfig {
  stimulus: string;
  correct_category: string;
  trial_type?: string;
}

export interface QuestionnaireConfig {
  instrument_key: string;
  title: string;
  items: QuestionnaireItem[];
}

export interface QuestionnaireItem {
  key: string;
  text: string;
  scale_min?: number;
  scale_max?: number;
  scale_min_label?: string;
  scale_max_label?: string;
  type?: string;
}

export interface ConditionAssignment {
  assignment_payload: Record<string, unknown>;
  randomization_seed: string | null;
}

export interface ComprehensionResult {
  passed: boolean;
  correct_count: number;
  total_count: number;
  feedback: Record<string, boolean> | null;
}

export interface TrialEventPayload {
  study_key: string;
  block_number: number;
  trial_number: number;
  event_type: string;
  event_payload: Record<string, unknown> | null;
}

export interface QuestionnairePayload {
  study_key: string;
  instrument_key: string;
  response_payload: Record<string, unknown>;
}

export interface CompletionResponse {
  completion_code: string;
  completed_at: string;
}

export interface StudyListItem {
  study_key: string;
  title: string;
  version: string;
  description: string;
}

// --- API client ---

const API_BASE = import.meta.env.VITE_API_BASE_URL || '';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(error.detail || res.statusText);
  }
  return res.json();
}

export const api = {
  listStudies: () =>
    request<StudyListItem[]>('/api/studies'),

  getStudyConfig: (studyKey: string) =>
    request<StudyConfig>(`/api/studies/${studyKey}/config`),

  createSession: (studyKey: string, prolificId?: string) =>
    request<SessionResponse>('/api/sessions', {
      method: 'POST',
      body: JSON.stringify({ study_key: studyKey, prolific_id: prolificId }),
    }),

  getSession: (sessionId: number) =>
    request<SessionResponse>(`/api/sessions/${sessionId}`),

  updateStep: (sessionId: number, step: string) =>
    request<SessionResponse>(`/api/sessions/${sessionId}/step`, {
      method: 'PATCH',
      body: JSON.stringify({ current_step: step }),
    }),

  submitConsent: (sessionId: number, consentVersion: string) =>
    request<unknown>(`/api/sessions/${sessionId}/consent`, {
      method: 'POST',
      body: JSON.stringify({ consent_version: consentVersion }),
    }),

  submitEligibility: (sessionId: number, age18OrOlder: boolean, englishFluent: boolean) =>
    request<{ eligible: boolean }>(`/api/sessions/${sessionId}/eligibility`, {
      method: 'POST',
      body: JSON.stringify({ age_18_or_older: age18OrOlder, english_fluent: englishFluent }),
    }),

  submitProlificId: (sessionId: number, prolificId: string) =>
    request<unknown>(`/api/sessions/${sessionId}/prolific-id`, {
      method: 'POST',
      body: JSON.stringify({ prolific_id: prolificId }),
    }),

  assignCondition: (sessionId: number) =>
    request<ConditionAssignment>(`/api/sessions/${sessionId}/assign-condition`, {
      method: 'POST',
    }),

  submitComprehensionCheck: (sessionId: number, studyKey: string, answers: Record<string, string>) =>
    request<ComprehensionResult>(`/api/sessions/${sessionId}/comprehension-check`, {
      method: 'POST',
      body: JSON.stringify({ study_key: studyKey, answers }),
    }),

  submitTrial: (sessionId: number, trial: TrialEventPayload) =>
    request<unknown>(`/api/sessions/${sessionId}/trials`, {
      method: 'POST',
      body: JSON.stringify(trial),
    }),

  submitTrialBatch: (sessionId: number, events: TrialEventPayload[]) =>
    request<unknown>(`/api/sessions/${sessionId}/trials/batch`, {
      method: 'POST',
      body: JSON.stringify({ events }),
    }),

  submitQuestionnaire: (sessionId: number, data: QuestionnairePayload) =>
    request<unknown>(`/api/sessions/${sessionId}/questionnaire`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  completeSession: (sessionId: number) =>
    request<CompletionResponse>(`/api/sessions/${sessionId}/complete`, {
      method: 'POST',
    }),
};
