export const STUDY_STEPS = [
  'welcome',
  'consent',
  'eligibility',
  'prolific-id',
  'instructions',
  'comprehension',
  'practice',
  'task',
  'questionnaire',
  'complete',
] as const;

export type StudyStep = (typeof STUDY_STEPS)[number];

export function getNextStep(current: StudyStep): StudyStep | null {
  const idx = STUDY_STEPS.indexOf(current);
  if (idx < 0 || idx >= STUDY_STEPS.length - 1) return null;
  return STUDY_STEPS[idx + 1];
}

export function getStepIndex(step: StudyStep): number {
  return STUDY_STEPS.indexOf(step);
}
