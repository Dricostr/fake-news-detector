import { useState, useEffect } from 'react';
import { adminService } from '../../services/predictions';

const AdminPredictions = () => {
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchPredictions();
  }, []);

  const fetchPredictions = async () => {
    try {
      const data = await adminService.getAllPredictions();
      setPredictions(data);
    } catch (err) {
      setError('Failed to load predictions');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div style={styles.container}>Loading...</div>;
  }

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>📝 All Predictions</h2>

      {error && <div style={styles.error}>{error}</div>}

      <div style={styles.list}>
        {predictions.map((item) => (
          <div key={item.id} style={styles.card}>
            <div style={styles.header}>
              <span style={{
                ...styles.badge,
                backgroundColor: item.result === 'fake' ? '#dc2626' : '#10b981'
              }}>
                {item.result.toUpperCase()}
              </span>
              <span style={styles.userId}>User ID: {item.user_id}</span>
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
              {item.news_text.length > 200 
                ? item.news_text.substring(0, 200) + '...' 
                : item.news_text}
            </p>

            <div style={styles.footer}>
              <span style={styles.confidence}>
                Confidence: {(item.confidence_score * 100).toFixed(0)}%
              </span>
              <span style={styles.id}>ID: {item.id}</span>
            </div>
          </div>
        ))}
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
    marginBottom: '1rem',
    maxWidth: '1000px',
    margin: '0 auto 1rem'
  },
  list: {
    maxWidth: '1000px',
    margin: '0 auto',
    display: 'flex',
    flexDirection: 'column',
    gap: '1rem'
  },
  card: {
    backgroundColor: '#fff',
    padding: '1.5rem',
    borderRadius: '0.5rem',
    boxShadow: '0 2px 4px rgba(0,0,0,0.1)',
    border: '1px solid #e2e8f0'
  },
  header: {
    display: 'flex',
    gap: '1rem',
    alignItems: 'center',
    marginBottom: '1rem',
    flexWrap: 'wrap'
  },
  badge: {
    padding: '0.25rem 0.75rem',
    borderRadius: '0.25rem',
    color: '#fff',
    fontSize: '0.75rem',
    fontWeight: '600'
  },
  userId: {
    color: '#3b82f6',
    fontSize: '0.875rem',
    fontWeight: '500'
  },
  date: {
    color: '#64748b',
    fontSize: '0.875rem',
    marginLeft: 'auto'
  },
  text: {
    color: '#334155',
    lineHeight: '1.6',
    marginBottom: '1rem'
  },
  footer: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingTop: '0.75rem',
    borderTop: '1px solid #e2e8f0'
  },
  confidence: {
    color: '#475569',
    fontSize: '0.875rem',
    fontWeight: '500'
  },
  id: {
    color: '#94a3b8',
    fontSize: '0.75rem'
  }
};

export default AdminPredictions;