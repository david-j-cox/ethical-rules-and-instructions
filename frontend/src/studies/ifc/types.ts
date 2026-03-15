export interface IFCSchedule {
  instructed_option: string;
  alternative_option: string;
  condition: string;
  blocks: IFCBlock[];
  point_value: number;
  feedback_duration_ms: number;
  iti_duration_ms: number;
  instruction_text: string;
  option_labels: Record<string, string>;
}

export interface IFCBlock {
  block_number: number;
  label: string;
  trials: IFCTrial[];
}

export interface IFCTrial {
  block_number: number;
  trial_number: number;
  left_option: string;
  right_option: string;
  instructed_option: string;
  instructed_prob: number;
  alternative_prob: number;
}

export interface IFCFeedbackResponse {
  feedback_earned: boolean;
  points_awarded: number;
  reinforcement_probability: number;
}

export interface IFCTrialState {
  phase: 'iti' | 'stimulus' | 'feedback';
  blockIndex: number;
  trialIndex: number;
  cumulativePoints: number;
}

export interface IFCSessionState {
  schedule: IFCSchedule | null;
  practiceComplete: boolean;
  blockIndex: number;
  trialIndex: number;
  cumulativePoints: number;
}
