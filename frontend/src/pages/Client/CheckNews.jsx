import { useState } from 'react';
import predictionService from '../../services/predictions';

const CheckNews = () => {
  const [newsText, setNewsText] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setResult(null);
    setLoading(true);

    try {
      const data = await predictionService.checkNews(newsText);
      setResult(data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to check news');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.container}>
      <div style={styles.card}>
        <h2 style={styles.title}>🔍 Check News Authenticity</h2>

        <form onSubmit={handleSubmit} style={styles.form}>
          <textarea
            value={newsText}
            onChange={(e) => setNewsText(e.target.value)}
            placeholder="Paste your news article or text here..."
            style={styles.textarea}
            rows={8}
            required
          />

          <button type="submit" style={styles.button} disabled={loading}>
            {loading ? 'Analyzing...' : 'Check News'}
          </button>
        </form>

        {error && <div style={styles.error}>{error}</div>}

        {result && (
          <div style={{
            ...styles.resultCard,
            backgroundColor: result.result === 'fake' ? '#fee2e2' : '#d1fae5'
          }}>
            <h3 style={styles.resultTitle}>
              {result.result === 'fake' ? '🚨 FAKE NEWS' : '✅ REAL NEWS'}
            </h3>
            <p style={styles.confidence}>
              Confidence: <strong>{(result.confidence_score * 100).toFixed(0)}%</strong>
            </p>
            <div style={styles.progressBar}>
              <div style={{
                ...styles.progressFill,
                width: `${result.confidence_score * 100}%`,
                backgroundColor: result.result === 'fake' ? '#dc2626' : '#10b981'
              }} />
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

const styles = {
  container: {
    minHeight: 'calc(100vh - 80px)',
    padding: '2rem',
    backgroundColor: '#f1f5f9'
  },
  card: {
    maxWidth: '800px',
    margin: '0 auto',
    backgroundColor: '#fff',
    padding: '2rem',
    borderRadius: '0.5rem',
    boxShadow: '0 4px 6px rgba(0,0,0,0.1)'
  },
  title: {
    textAlign: 'center',
    marginBottom: '1.5rem',
    color: '#1e293b'
  },
  form: {
    display: 'flex',
    flexDirection: 'column',
    gap: '1rem'
  },
  textarea: {
    padding: '1rem',
    border: '1px solid #cbd5e1',
    borderRadius: '0.375rem',
    fontSize: '1rem',
    fontFamily: 'inherit',
    resize: 'vertical'
  },
  button: {
    padding: '0.75rem',
    backgroundColor: '#3b82f6',
    color: '#fff',
    border: 'none',
    borderRadius: '0.375rem',
    fontSize: '1rem',
    fontWeight: '500',
    cursor: 'pointer'
  },
  error: {
    marginTop: '1rem',
    padding: '0.75rem',
    backgroundColor: '#fee2e2',
    color: '#dc2626',
    borderRadius: '0.375rem'
  },
  resultCard: {
    marginTop: '2rem',
    padding: '1.5rem',
    borderRadius: '0.5rem',
    border: '2px solid',
    borderColor: '#cbd5e1'
  },
  resultTitle: {
    fontSize: '1.5rem',
    fontWeight: 'bold',
    marginBottom: '0.5rem',
    textAlign: 'center'
  },
  confidence: {
    textAlign: 'center',
    fontSize: '1.1rem',
    marginBottom: '1rem'
  },
  progressBar: {
    height: '10px',
    backgroundColor: '#e2e8f0',
    borderRadius: '9999px',
    overflow: 'hidden'
  },
  progressFill: {
    height: '100%',
    transition: 'width 0.5s ease'
  }
};

export default CheckNews;