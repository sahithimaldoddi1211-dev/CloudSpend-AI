import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid } from 'recharts';
import { analytics } from '../api/client';
import { useAuth } from '../AuthContext';

const COLORS = ['#667eea', '#f6ad55', '#68d391', '#fc8181', '#63b3ed', '#b794f4', '#fbb6ce', '#90cdf4'];

const card = { background: '#fff', borderRadius: 12, padding: 24, boxShadow: '0 2px 12px rgba(0,0,0,0.08)' };

export default function Dashboard() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [summary, setSummary] = useState(null);
  const [forecast, setForecast] = useState(null);
  const [trends, setTrends] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([analytics.summary(), analytics.forecast(), analytics.trends()])
      .then(([s, f, t]) => { setSummary(s.data); setForecast(f.data); setTrends(t.data); })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div style={{ padding: 40, textAlign: 'center', color: '#667eea', fontSize: 18 }}>Loading dashboard...</div>;

  const monthNames = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  const trendData = trends.map(t => ({ name: `${monthNames[t.month - 1]} ${t.year}`, total: t.total }));

  return (
    <div style={{ padding: 28, maxWidth: 1200, margin: '0 auto' }}>
      <div style={{ marginBottom: 24 }}>
        <h1 style={{ fontSize: 24, fontWeight: 800, color: '#1a202c' }}>Welcome back, {user?.name?.split(' ')[0]}! 👋</h1>
        <p style={{ color: '#718096', marginTop: 4 }}>Here's your financial overview for this month.</p>
      </div>

      {/* Stat cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 16, marginBottom: 24 }}>
        {[
          { label: 'Spent This Month', value: `$${summary?.total_spent?.toFixed(2) || '0.00'}`, color: '#667eea', icon: '💰' },
          { label: 'Budget Remaining', value: `$${summary?.remaining?.toFixed(2) || '0.00'}`, color: summary?.remaining < 0 ? '#e53e3e' : '#38a169', icon: '🎯' },
          { label: 'Budget Used', value: `${summary?.percent_used?.toFixed(1) || 0}%`, color: summary?.percent_used > 90 ? '#e53e3e' : '#f6ad55', icon: '📊' },
          { label: 'Anomalies Detected', value: summary?.anomaly_count || 0, color: '#e53e3e', icon: '⚠️' },
        ].map((s) => (
          <div key={s.label} style={{ ...card, borderLeft: `4px solid ${s.color}` }}>
            <div style={{ fontSize: 24, marginBottom: 8 }}>{s.icon}</div>
            <div style={{ fontSize: 26, fontWeight: 800, color: s.color }}>{s.value}</div>
            <div style={{ fontSize: 13, color: '#718096', marginTop: 4 }}>{s.label}</div>
          </div>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginBottom: 20 }}>
        {/* Spending by category pie */}
        <div style={card}>
          <h3 style={{ fontWeight: 700, marginBottom: 16, color: '#2d3748' }}>Spending by Category</h3>
          {summary?.categories?.length > 0 ? (
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie data={summary.categories} dataKey="total" nameKey="category" cx="50%" cy="50%" outerRadius={90} label={({ category, percent }) => `${category} ${(percent * 100).toFixed(0)}%`}>
                  {summary.categories.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip formatter={(v) => `$${v.toFixed(2)}`} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div style={{ textAlign: 'center', padding: 60, color: '#aaa' }}>
              No expenses yet.{' '}
              <span style={{ color: '#667eea', cursor: 'pointer', fontWeight: 600 }} onClick={() => navigate('/expenses')}>Add one!</span>
            </div>
          )}
        </div>

        {/* Monthly trends bar */}
        <div style={card}>
          <h3 style={{ fontWeight: 700, marginBottom: 16, color: '#2d3748' }}>Monthly Spending Trend</h3>
          {trendData.length > 0 ? (
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={trendData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} tickFormatter={(v) => `$${v}`} />
                <Tooltip formatter={(v) => [`$${v.toFixed(2)}`, 'Total']} />
                <Bar dataKey="total" fill="#667eea" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div style={{ textAlign: 'center', padding: 60, color: '#aaa' }}>No trend data yet.</div>
          )}
        </div>
      </div>

      {/* Forecast */}
      {forecast && (
        <div style={card}>
          <h3 style={{ fontWeight: 700, marginBottom: 16, color: '#2d3748' }}>📅 Month-End Forecast</h3>
          <div style={{ display: 'flex', alignItems: 'center', gap: 24, marginBottom: 20 }}>
            <div>
              <div style={{ fontSize: 13, color: '#718096' }}>Projected Total</div>
              <div style={{ fontSize: 28, fontWeight: 800, color: forecast.over_budget ? '#e53e3e' : '#38a169' }}>
                ${forecast.total_forecast?.toFixed(2)}
              </div>
            </div>
            <div style={{ fontSize: 24 }}>{forecast.over_budget ? '🚨 Over Budget!' : '✅ On Track'}</div>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(180px, 1fr))', gap: 10 }}>
            {forecast.forecasts?.filter(f => f.current_spent > 0).map((f) => (
              <div key={f.category} style={{ padding: 12, borderRadius: 8, background: f.over_budget ? '#fff5f5' : '#f7fafc', border: `1px solid ${f.over_budget ? '#fed7d7' : '#e2e8f0'}` }}>
                <div style={{ fontSize: 12, fontWeight: 600, color: '#4a5568', textTransform: 'capitalize' }}>{f.category}</div>
                <div style={{ fontSize: 16, fontWeight: 700, color: f.over_budget ? '#e53e3e' : '#2d3748' }}>${f.predicted_month_end?.toFixed(2)}</div>
                <div style={{ fontSize: 11, color: '#a0aec0' }}>limit: ${f.budget_limit?.toFixed(2)}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
