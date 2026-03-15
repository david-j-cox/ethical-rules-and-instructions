/**
 * Route-level component that delegates to study-specific pages
 * when a custom implementation exists, falling back to the shared default.
 */
import { useParams } from 'react-router-dom';
import { IFCInstructionsPage, IFCPracticePage, IFCTaskPage } from '../studies/ifc';

import InstructionsPage from './InstructionsPage';
import PracticePage from './PracticePage';
import TaskPage from './TaskPage';

const IFC_KEY = 'instruction_following_conflict_v1';

export function StudyInstructionsPage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  if (studyKey === IFC_KEY) return <IFCInstructionsPage />;
  return <InstructionsPage />;
}

export function StudyPracticePage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  if (studyKey === IFC_KEY) return <IFCPracticePage />;
  return <PracticePage />;
}

export function StudyTaskPage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  if (studyKey === IFC_KEY) return <IFCTaskPage />;
  return <TaskPage />;
}
