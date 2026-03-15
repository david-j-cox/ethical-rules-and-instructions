import { Routes, Route } from 'react-router-dom';
import StudyListPage from '../pages/StudyListPage';
import WelcomePage from '../pages/WelcomePage';
import ConsentPage from '../pages/ConsentPage';
import EligibilityPage from '../pages/EligibilityPage';
import ProlificIdPage from '../pages/ProlificIdPage';
import ComprehensionCheckPage from '../pages/ComprehensionCheckPage';
import QuestionnairePage from '../pages/QuestionnairePage';
import CompletionPage from '../pages/CompletionPage';
import { StudyInstructionsPage, StudyPracticePage, StudyTaskPage } from '../pages/StudyRouter';

export default function App() {
  return (
    <div className="app-container">
      <Routes>
        <Route path="/" element={<StudyListPage />} />
        <Route path="/study/:studyKey/welcome" element={<WelcomePage />} />
        <Route path="/study/:studyKey/consent" element={<ConsentPage />} />
        <Route path="/study/:studyKey/eligibility" element={<EligibilityPage />} />
        <Route path="/study/:studyKey/prolific-id" element={<ProlificIdPage />} />
        <Route path="/study/:studyKey/instructions" element={<StudyInstructionsPage />} />
        <Route path="/study/:studyKey/comprehension" element={<ComprehensionCheckPage />} />
        <Route path="/study/:studyKey/practice" element={<StudyPracticePage />} />
        <Route path="/study/:studyKey/task" element={<StudyTaskPage />} />
        <Route path="/study/:studyKey/questionnaire" element={<QuestionnairePage />} />
        <Route path="/study/:studyKey/complete" element={<CompletionPage />} />
      </Routes>
    </div>
  );
}
