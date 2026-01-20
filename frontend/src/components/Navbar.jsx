import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const Navbar = () => {
  const { user, logout, isAuthenticated, isAdmin } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <nav style={styles.nav}>
      <div style={styles.container}>
        <Link to="/" style={styles.logo}>
          🔍 Fake News Detector
        </Link>
        
        <div style={styles.links}>
          {isAuthenticated ? (
            <>
              <span style={styles.username}>👤 {user.username}</span>
              <span style={styles.badge}>{user.role}</span>
              
              {isAdmin ? (
                <>
                  <Link to="/admin/dashboard" style={styles.link}>Dashboard</Link>
                  <Link to="/admin/users" style={styles.link}>Users</Link>
                  <Link to="/admin/predictions" style={styles.link}>Predictions</Link>
                </>
              ) : (
                <>
                  <Link to="/client/check" style={styles.link}>Check News</Link>
                  <Link to="/client/history" style={styles.link}>History</Link>
                </>
              )}
              
              <button onClick={handleLogout} style={styles.logoutBtn}>
                Logout
              </button>
            </>
          ) : (
            <>
              <Link to="/login" style={styles.link}>Login</Link>
              <Link to="/register" style={styles.link}>Register</Link>
            </>
          )}
        </div>
      </div>
    </nav>
  );
};

const styles = {
  nav: {
    backgroundColor: '#1e293b',
    padding: '1rem 0',
    boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
  },
  container: {
    maxWidth: '1200px',
    margin: '0 auto',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: '0 2rem'
  },
  logo: {
    fontSize: '1.5rem',
    fontWeight: 'bold',
    color: '#fff',
    textDecoration: 'none'
  },
  links: {
    display: 'flex',
    gap: '1.5rem',
    alignItems: 'center'
  },
  link: {
    color: '#e2e8f0',
    textDecoration: 'none',
    fontSize: '1rem',
    transition: 'color 0.2s'
  },
  username: {
    color: '#94a3b8',
    fontSize: '0.9rem'
  },
  badge: {
    backgroundColor: '#3b82f6',
    color: '#fff',
    padding: '0.25rem 0.75rem',
    borderRadius: '9999px',
    fontSize: '0.75rem',
    textTransform: 'uppercase',
    fontWeight: '600'
  },
  logoutBtn: {
    backgroundColor: '#ef4444',
    color: '#fff',
    border: 'none',
    padding: '0.5rem 1rem',
    borderRadius: '0.375rem',
    cursor: 'pointer',
    fontSize: '0.9rem'
  }
};

export default Navbar;
