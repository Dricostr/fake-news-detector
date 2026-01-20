import { useState, useEffect } from 'react';
import { adminService } from '../../services/predictions';

const AdminUsers = () => {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchUsers();
  }, []);

  const fetchUsers = async () => {
    try {
      const data = await adminService.getAllUsers();
      setUsers(data);
    } catch (err) {
      setError('Failed to load users');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div style={styles.container}>Loading...</div>;
  }

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>👥 All Users</h2>

      {error && <div style={styles.error}>{error}</div>}

      <div style={styles.tableContainer}>
        <table style={styles.table}>
          <thead>
            <tr style={styles.headerRow}>
              <th style={styles.th}>ID</th>
              <th style={styles.th}>Username</th>
              <th style={styles.th}>Email</th>
              <th style={styles.th}>Role</th>
              <th style={styles.th}>Created At</th>
            </tr>
          </thead>
          <tbody>
            {users.map((user) => (
              <tr key={user.id} style={styles.row}>
                <td style={styles.td}>{user.id}</td>
                <td style={styles.td}>{user.username}</td>
                <td style={styles.td}>{user.email}</td>
                <td style={styles.td}>
                  <span style={{
                    ...styles.badge,
                    backgroundColor: user.role === 'admin' ? '#f59e0b' : '#3b82f6'
                  }}>
                    {user.role}
                  </span>
                </td>
                <td style={styles.td}>
                  {new Date(user.created_at).toLocaleDateString('en-US', {
                    year: 'numeric',
                    month: 'short',
                    day: 'numeric'
                  })}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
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
    marginBottom: '1rem'
  },
  tableContainer: {
    backgroundColor: '#fff',
    borderRadius: '0.5rem',
    boxShadow: '0 4px 6px rgba(0,0,0,0.1)',
    overflow: 'hidden',
    maxWidth: '1200px',
    margin: '0 auto'
  },
  table: {
    width: '100%',
    borderCollapse: 'collapse'
  },
  headerRow: {
    backgroundColor: '#1e293b'
  },
  th: {
    padding: '1rem',
    textAlign: 'left',
    color: '#fff',
    fontWeight: '600'
  },
  row: {
    borderBottom: '1px solid #e2e8f0'
  },
  td: {
    padding: '1rem',
    color: '#334155'
  },
  badge: {
    padding: '0.25rem 0.75rem',
    borderRadius: '0.25rem',
    color: '#fff',
    fontSize: '0.75rem',
    fontWeight: '600',
    textTransform: 'uppercase'
  }
};

export default AdminUsers;