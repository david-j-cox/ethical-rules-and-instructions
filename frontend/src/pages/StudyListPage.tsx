import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, StudyListItem } from '../api/client';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';

export default function StudyListPage() {
  const [studies, setStudies] = useState<StudyListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = () => {
    setLoading(true);
    api.listStudies()
      .then(setStudies)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  };

  useEffect(load, []);

  if (loading) return <LoadingSpinner />;
  if (error) return <ErrorMessage message={error} onRetry={load} />;

  return (
    <div>
      <h1>Available Studies</h1>
      {studies.length === 0 ? (
        <p className="text-muted">No studies available at this time.</p>
      ) : (
        <ul className="study-list">
          {studies.map((s) => (
            <li key={s.study_key}>
              <Link to={`/study/${s.study_key}/welcome`}>
                <strong>{s.title}</strong>
                <br />
                <span className="text-muted">{s.description}</span>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
