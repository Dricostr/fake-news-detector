import { useState, useEffect } from 'react';
import predictionService from '../../services/predictions';

const History = () => {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const data = await predictionService.getHistory();
      setHistory(data);
    } catch (err) {
      setError('Failed to load history');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div style={styles.container}>Loading...</div>;
  }

  return (
    <div style={styles.container}>
      <div style={styles.card}>
        <h2 style={styles.title}>📊 Your Analysis History</h2>

        {error && <div style={styles.error}>{error}</div>}

        {history.length === 0 ? (
          <p style={styles.empty}>No analysis history yet. Start checking news!</p>
        ) : (
          <div style={styles.list}>
            {history.map((item) => (
              <div key={item.id} style={styles.item}>
                <div style={styles.itemHeader}>
                  <span style={{
                    ...styles.badge,
                    backgroundColor: item.result === 'fake' ? '#dc2626' : '#10b981'
                  }}>
                    {item.result.toUpperCase()}
                  </span>
                  <span style={styles.date}>
                    {new Date(item.created_at).toLocaleDateString('en-US', {
                      year: 'numeric',
                      month: 'short',
                      day: 'numeric',
                      hour: '2-digit',
                      minute: '2-digit'
                    })}
                  </span>
                </div>
                
                <p style={styles.text}>
                  {item.news_text.length > 150 
                    ? item.news_text.substring(0, 150) + '...' 
                    : item.news_text}
                </p>
                
                <div style={styles.confidence}>
                  Confidence: {(item.confidence_score * 100).toFixed(0)}%
                </div>
              </div>
            ))}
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
    maxWidth: '900px',
    margin: '0 auto',
    backgroundColor: '#fff',
    padding: '2rem',
    borderRadius: '0.5rem',
    boxShadow: '0 4px 6px rgba(0,0,0,0.1)'
  },
  title: {
    textAlign: 'center',
    marginBottom: '2rem',
    color: '#1e293b'
  },
  error: {
    padding: '0.75rem',
    backgroundColor: '#fee2e2',
    color: '#dc2626',
    borderRadius: '0.375rem',
    marginBottom: '1rem'
  },
  empty: {
    textAlign: 'center',
    color: '#64748b',
    padding: '2rem'
  },
  list: {
    display: 'flex',
    flexDirection: 'column',
    gap: '1rem'
  },
  item: {
    padding: '1rem',
    border: '1px solid #e2e8f0',
    borderRadius: '0.375rem',
    backgroundColor: '#f8fafc'
  },
  itemHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '0.75rem'
  },
  badge: {
    padding: '0.25rem 0.75rem',
    borderRadius: '0.25rem',
    color: '#fff',
    fontSize: '0.75rem',
    fontWeight: '600'
  },
  date: {
    color: '#64748b',
    fontSize: '0.875rem'
  },
  text: {
    color: '#334155',
    lineHeight: '1.5',
    marginBottom: '0.5rem'
  },
  confidence: {
    fontSize: '0.875rem',
    color: '#475569',
    fontWeight: '500'
  }
};

export default History;