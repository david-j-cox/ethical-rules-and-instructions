interface QuitButtonProps {
  onQuit?: () => void;
}

export default function QuitButton({ onQuit }: QuitButtonProps) {
  const handleClick = () => {
    const confirmed = window.confirm(
      'Are you sure you want to quit? Your progress may be lost.'
    );
    if (confirmed) {
      sessionStorage.removeItem('experiment_session');
      if (onQuit) {
        onQuit();
      } else {
        window.location.href = '/';
      }
    }
  };

  return (
    <div className="quit-container">
      <button className="btn btn-secondary" onClick={handleClick}>
        Exit Study
      </button>
    </div>
  );
}
