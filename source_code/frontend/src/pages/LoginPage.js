import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../AuthContext';

const styles = {
  page: { minHeight: '100vh', background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 20 },
  card: { background: '#fff', borderRadius: 16, padding: 40, width: '100%', maxWidth: 420, boxShadow: '0 20px 60px rgba(0,0,0,0.3)' },
  logo: { textAlign: 'center', marginBottom: 28 },
  logoIcon: { fontSize: 40, marginBottom: 8 },
  logoText: { fontSize: 26, fontWeight: 800, color: '#667eea' },
  logoSub: { fontSize: 13, color: '#888', marginTop: 4 },
  tabs: { display: 'flex', marginBottom: 28, borderRadius: 8, overflow: 'hidden', border: '1px solid #e2e8f0' },
  tab: { flex: 1, padding: '10px 0', border: 'none', cursor: 'pointer', fontSize: 14, fontWeight: 600, transition: 'all 0.2s' },
  tabActive: { background: '#667eea', color: '#fff' },
  tabInactive: { background: '#fff', color: '#888' },
  label: { display: 'block', fontSize: 13, fontWeight: 600, color: '#4a5568', marginBottom: 6 },
  input: { width: '100%', padding: '10px 14px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: 14, marginBottom: 16, outline: 'none', transition: 'border 0.2s' },
  btn: { width: '100%', padding: '12px', background: 'linear-gradient(135deg, #667eea, #764ba2)', color: '#fff', border: 'none', borderRadius: 8, fontSize: 15, fontWeight: 700, cursor: 'pointer', marginTop: 4 },
  error: { background: '#fff5f5', border: '1px solid #fed7d7', color: '#c53030', padding: '10px 14px', borderRadius: 8, fontSize: 13, marginBottom: 16 },
};

export default function LoginPage() {
  const [mode, setMode] = useState('login');
  const [form, setForm] = useState({ email: '', password: '', name: '', monthly_budget: 1500 });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login, register } = useAuth();
  const navigate = useNavigate();

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  const submit = async () => {
    setError('');
    setLoading(true);
    try {
      if (mode === 'login') {
        await login(form.email, form.password);
      } else {
        await register({ ...form, monthly_budget: parseFloat(form.monthly_budget) });
      }
      navigate('/');
    } catch (err) {
      setError(err.response?.data?.detail || 'Something went wrong. Try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.page}>
      <div style={styles.card}>
        <div style={styles.logo}>
          <div style={styles.logoIcon}>💸</div>
          <div style={styles.logoText}>CloudSpend AI</div>
          <div style={styles.logoSub}>Intelligent Student Expense Tracker</div>
        </div>

        <div style={styles.tabs}>
          {['login', 'register'].map((m) => (
            <button key={m} style={{ ...styles.tab, ...(mode === m ? styles.tabActive : styles.tabInactive) }} onClick={() => setMode(m)}>
              {m === 'login' ? 'Sign In' : 'Sign Up'}
            </button>
          ))}
        </div>

        {error && <div style={styles.error}>{error}</div>}

        {mode === 'register' && (
          <>
            <label style={styles.label}>Full Name</label>
            <input style={styles.input} placeholder="Jane Smith" value={form.name} onChange={set('name')} />
          </>
        )}

        <label style={styles.label}>Email</label>
        <input style={styles.input} type="email" placeholder="you@iu.edu" value={form.email} onChange={set('email')} />

        <label style={styles.label}>Password</label>
        <input style={styles.input} type="password" placeholder="••••••••" value={form.password} onChange={set('password')} />

        {mode === 'register' && (
          <>
            <label style={styles.label}>Monthly Budget ($)</label>
            <input style={styles.input} type="number" placeholder="1500" value={form.monthly_budget} onChange={set('monthly_budget')} />
          </>
        )}

        <button style={styles.btn} onClick={submit} disabled={loading}>
          {loading ? 'Please wait...' : mode === 'login' ? 'Sign In' : 'Create Account'}
        </button>
      </div>
    </div>
  );
}
