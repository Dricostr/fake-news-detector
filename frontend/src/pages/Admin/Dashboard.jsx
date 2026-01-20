import { useState, useEffect } from 'react';
import { adminService } from '../../services/predictions';

const AdminDashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const data = await adminService.getStats();
      setStats(data);
    } catch (err) {
      setError('Failed to load statistics');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div style={styles.container}>Loading...</div>;
  }

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>📊 Admin Dashboard</h2>

      {error && <div style={styles.error}>{error}</div>}

      {stats && (
        <div style={styles.grid}>
          <div style={styles.statCard}>
            <div style={styles.statIcon}>👥</div>
            <div style={styles.statValue}>{stats.total_users}</div>
            <div style={styles.statLabel}>Total Users</div>
          </div>

          <div style={styles.statCard}>
            <div style={styles.statIcon}>📝</div>
            <div style={styles.statValue}>{stats.total_predictions}</div>
            <div style={styles.statLabel}>Total Predictions</div>
          </div>

          <div style={{ ...styles.statCard, borderColor: '#dc2626' }}>
            <div style={styles.statIcon}>🚨</div>
            <div style={{ ...styles.statValue, color: '#dc2626' }}>
              {stats.fake_news_count}
            </div>
            <div style={styles.statLabel}>Fake News Detected</div>
          </div>

          <div style={{ ...styles.statCard, borderColor: '#10b981' }}>
            <div style={styles.statIcon}>✅</div>
            <div style={{ ...styles.statValue, color: '#10b981' }}>
              {stats.real_news_count}
            </div>
            <div style={styles.statLabel}>Real News</div>
          </div>

          <div style={styles.statCard}>
            <div style={styles.statIcon}>📊</div>
            <div style={styles.statValue}>{stats.fake_percentage}%</div>
            <div style={styles.statLabel}>Fake News Rate</div>
          </div>
        </div>
      )}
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
    maxWidth: '800px',
    margin: '0 auto 1rem'
  },
  grid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))',
    gap: '1.5rem',
    maxWidth: '1200px',
    margin: '0 auto'
  },
  statCard: {
    backgroundColor: '#fff',
    padding: '2rem',
    borderRadius: '0.5rem',
    boxShadow: '0 4px 6px rgba(0,0,0,0.1)',
    textAlign: 'center',
    border: '2px solid #e2e8f0'
  },
  statIcon: {
    fontSize: '3rem',
    marginBottom: '0.5rem'
  },
  statValue: {
    fontSize: '2.5rem',
    fontWeight: 'bold',
    color: '#1e293b',
    marginBottom: '0.5rem'
  },
  statLabel: {
    color: '#64748b',
    fontSize: '1rem'
  }
};

export default AdminDashboard;