import { useParams, useNavigate } from 'react-router-dom';
import { useStudyConfig } from '../hooks/useStudyConfig';
import { useSession } from '../hooks/useSession';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import ProgressBar from '../components/ProgressBar';
import QuitButton from '../components/QuitButton';

export default function InstructionsPage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  const navigate = useNavigate();
  const { config, loading } = useStudyConfig(studyKey);
  const { session, updateStep } = useSession(studyKey);

  if (loading) return <LoadingSpinner />;
  if (!config || !session) return <ErrorMessage message="Session not found." />;

  const handleContinue = async () => {
    await updateStep('comprehension');
    navigate(`/study/${studyKey}/comprehension`);
  };

  return (
    <div>
      <QuitButton />
      <ProgressBar current={5} total={10} />
      <h1>Instructions</h1>
      <div className="card">
        <p style={{ whiteSpace: 'pre-wrap' }}>{config.instructions}</p>
      </div>
      <button className="btn btn-primary mt-4" onClick={handleContinue}>
        I Understand - Continue
      </button>
    </div>
  );
}
