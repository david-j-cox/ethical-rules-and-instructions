import { useParams, useNavigate } from 'react-router-dom';
import { useStudyConfig } from '../hooks/useStudyConfig';
import { useSession } from '../hooks/useSession';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import ProgressBar from '../components/ProgressBar';

export default function WelcomePage() {
  const { studyKey } = useParams<{ studyKey: string }>();
  const navigate = useNavigate();
  const { config, loading: configLoading, error: configError } = useStudyConfig(studyKey);
  const { session, loading: sessionLoading, createSession } = useSession(studyKey);

  if (configLoading || sessionLoading) return <LoadingSpinner />;
  if (configError) return <ErrorMessage message={configError} />;
  if (!config || !studyKey) return <ErrorMessage message="Study not found" />;

  // If session already exists and is past welcome, resume
  if (session && session.current_step !== 'welcome') {
    navigate(`/study/${studyKey}/${session.current_step}`, { replace: true });
    return null;
  }

  const handleBegin = async () => {
    try {
      if (!session) {
        await createSession(studyKey);
      }
      navigate(`/study/${studyKey}/consent`);
    } catch {
      // error is set in hook
    }
  };

  return (
    <div>
      <ProgressBar current={1} total={10} />
      <h1>{config.title}</h1>
      <div className="card">
        <p>{config.description}</p>
        {config.metadata.estimated_duration_minutes != null && (
          <p className="text-muted">
            Estimated duration: {String(config.metadata.estimated_duration_minutes)} minutes
          </p>
        )}
      </div>
      <button className="btn btn-primary mt-6" onClick={handleBegin}>
        Begin Study
      </button>
    </div>
  );
}
