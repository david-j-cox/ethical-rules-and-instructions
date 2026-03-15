import type { IFCSchedule, IFCFeedbackResponse } from './types';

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

export const ifcApi = {
  getSchedule: (sessionId: number) =>
    request<IFCSchedule>(`/api/studies/ifc/schedule/${sessionId}`),

  getFeedback: (sessionId: number, chosenOption: string, blockNumber: number, trialNumber: number) =>
    request<IFCFeedbackResponse>('/api/studies/ifc/feedback', {
      method: 'POST',
      body: JSON.stringify({
        session_id: sessionId,
        chosen_option: chosenOption,
        block_number: blockNumber,
        trial_number: trialNumber,
      }),
    }),
};
