export default function LoadingSpinner({ message = 'Loading...' }: { message?: string }) {
  return <div className="loading">{message}</div>;
}
