import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../AuthContext';

const navItems = [
  { path: '/', label: '📊 Dashboard' },
  { path: '/expenses', label: '💳 Expenses' },
  { path: '/analytics', label: '📈 Analytics' },
  { path: '/ai', label: '🤖 AI Assistant' },
];

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const s = {
    nav: { background: '#1a1a2e', color: '#fff', display: 'flex', alignItems: 'center', padding: '0 24px', height: 60, boxShadow: '0 2px 10px rgba(0,0,0,0.3)', position: 'sticky', top: 0, zIndex: 100 },
    logo: { fontSize: 20, fontWeight: 800, color: '#667eea', marginRight: 32, cursor: 'pointer', whiteSpace: 'nowrap' },
    links: { display: 'flex', gap: 4, flex: 1 },
    link: { padding: '6px 14px', borderRadius: 8, cursor: 'pointer', fontSize: 14, fontWeight: 500, border: 'none', background: 'transparent', color: '#aaa', transition: 'all 0.2s' },
    linkActive: { background: '#667eea22', color: '#667eea' },
    right: { display: 'flex', alignItems: 'center', gap: 12 },
    user: { fontSize: 13, color: '#aaa' },
    logoutBtn: { padding: '6px 14px', background: '#e53e3e22', color: '#fc8181', border: '1px solid #e53e3e44', borderRadius: 8, cursor: 'pointer', fontSize: 13, fontWeight: 600 },
  };

  return (
    <nav style={s.nav}>
      <div style={s.logo} onClick={() => navigate('/')}>💸 CloudSpend AI</div>
      <div style={s.links}>
        {navItems.map((item) => (
          <button
            key={item.path}
            style={{ ...s.link, ...(location.pathname === item.path ? s.linkActive : {}) }}
            onClick={() => navigate(item.path)}
          >
            {item.label}
          </button>
        ))}
      </div>
      <div style={s.right}>
        <span style={s.user}>👤 {user?.name?.split(' ')[0]}</span>
        <button style={s.logoutBtn} onClick={logout}>Logout</button>
      </div>
    </nav>
  );
}
