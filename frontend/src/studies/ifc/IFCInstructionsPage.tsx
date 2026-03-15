import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useStudyConfig } from '../../hooks/useStudyConfig';
import { useSession } from '../../hooks/useSession';
import { ifcApi } from './api';
import type { IFCSchedule } from './types';
import LoadingSpinner from '../../components/LoadingSpinner';
import ErrorMessage from '../../components/ErrorMessage';
import ProgressBar from '../../components/ProgressBar';
import QuitButton from '../../components/QuitButton';
import './ifc.css';

export default function IFCInstructionsPage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  const navigate = useNavigate();
  const { config, loading: configLoading } = useStudyConfig(studyKey);
  const { session, updateStep } = useSession(studyKey);
  const [schedule, setSchedule] = useState<IFCSchedule | null>(null);

  useEffect(() => {
    if (!session) return;
    ifcApi.getSchedule(session.session_id)
      .then(setSchedule)
      .catch(() => { /* will use config fallback */ });
  }, [session]);

  if (configLoading) return <LoadingSpinner />;
  if (!config || !session) return <ErrorMessage message="Session not found." />;

  // Split the instruction text to highlight the key instruction
  const baseInstructions = config.instructions.split('IMPORTANT:')[0];
  const keyInstruction = schedule
    ? schedule.instruction_text
    : (config.metadata.instruction_text as string) || '';

  const handleContinue = async () => {
    await updateStep('comprehension');
    navigate(`/study/${studyKey}/comprehension`);
  };

  return (
    <div>
      <QuitButton />
      <ProgressBar current={5} total={10} />
      <h1>Task Instructions</h1>
      <div className="card">
        <p style={{ whiteSpace: 'pre-wrap' }}>{baseInstructions}</p>
        {keyInstruction && (
          <div className="ifc-instruction-highlight">
            {keyInstruction}
          </div>
        )}
        <p>
          Your goal is to earn as many points as you can across all trials.
        </p>
        <p>
          You will first complete a short practice round to get familiar with
          the task, and then proceed to the main game.
        </p>
      </div>
      <button className="btn btn-primary mt-4" onClick={handleContinue}>
        I Understand — Continue
      </button>
    </div>
  );
}
