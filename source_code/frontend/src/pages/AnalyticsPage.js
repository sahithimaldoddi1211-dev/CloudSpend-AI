import React, { useEffect, useState } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, RadialBarChart, RadialBar, Legend } from 'recharts';
import { analytics } from '../api/client';

const card = { background: '#fff', borderRadius: 12, padding: 24, boxShadow: '0 2px 12px rgba(0,0,0,0.08)' };
const COLORS = ['#667eea','#f6ad55','#68d391','#fc8181','#63b3ed','#b794f4','#fbb6ce','#90cdf4'];

export default function AnalyticsPage() {
  const [summary, setSummary] = useState(null);
  const [forecast, setForecast] = useState(null);
  const [anomalies, setAnomalies] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([analytics.summary(), analytics.forecast(), analytics.anomalies()])
      .then(([s, f, a]) => { setSummary(s.data); setForecast(f.data); setAnomalies(a.data); })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div style={{ padding: 40, textAlign: 'center', color: '#667eea' }}>Loading analytics...</div>;

  const budgetData = forecast?.forecasts?.map((f, i) => ({
    name: f.category,
    spent: f.current_spent,
    predicted: f.predicted_month_end,
    budget: f.budget_limit,
    fill: COLORS[i % COLORS.length],
  })) || [];

  const radialData = summary?.categories?.map((c, i) => ({
    name: c.category,
    value: c.percent,
    fill: COLORS[i % COLORS.length],
  })) || [];

  return (
    <div style={{ padding: 28, maxWidth: 1100, margin: '0 auto' }}>
      <h1 style={{ fontSize: 22, fontWeight: 800, color: '#1a202c', marginBottom: 24 }}>📈 Analytics</h1>

      {/* Budget progress */}
      <div style={{ ...card, marginBottom: 20 }}>
        <h3 style={{ fontWeight: 700, marginBottom: 4, color: '#2d3748' }}>Budget Progress</h3>
        <p style={{ fontSize: 13, color: '#718096', marginBottom: 16 }}>
          ${summary?.total_spent?.toFixed(2)} spent of ${summary?.monthly_budget?.toFixed(2)} budget
        </p>
        <div style={{ background: '#f0f4f8', borderRadius: 10, height: 16, overflow: 'hidden' }}>
          <div style={{
            height: '100%',
            borderRadius: 10,
            background: summary?.percent_used > 90 ? '#e53e3e' : summary?.percent_used > 70 ? '#f6ad55' : '#667eea',
            width: `${Math.min(summary?.percent_used || 0, 100)}%`,
            transition: 'width 0.6s ease'
          }} />
        </div>
        <div style={{ fontSize: 12, color: '#a0aec0', marginTop: 6 }}>{summary?.percent_used?.toFixed(1)}% used</div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginBottom: 20 }}>
        {/* Category breakdown bar */}
        <div style={card}>
          <h3 style={{ fontWeight: 700, marginBottom: 16, color: '#2d3748' }}>Spending by Category</h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={summary?.categories || []} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis type="number" tickFormatter={v => `$${v}`} tick={{ fontSize: 11 }} />
              <YAxis type="category" dataKey="category" tick={{ fontSize: 11 }} width={80} />
              <Tooltip formatter={v => `$${v.toFixed(2)}`} />
              <Bar dataKey="total" fill="#667eea" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Forecast vs budget */}
        <div style={card}>
          <h3 style={{ fontWeight: 700, marginBottom: 16, color: '#2d3748' }}>Forecast vs Budget (by category)</h3>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={budgetData.filter(d => d.spent > 0)}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="name" tick={{ fontSize: 10 }} />
              <YAxis tickFormatter={v => `$${v}`} tick={{ fontSize: 11 }} />
              <Tooltip formatter={v => `$${v.toFixed(2)}`} />
              <Bar dataKey="spent" fill="#667eea" name="Spent" radius={[4,4,0,0]} />
              <Bar dataKey="predicted" fill="#f6ad55" name="Predicted" radius={[4,4,0,0]} />
              <Bar dataKey="budget" fill="#68d391" name="Budget" radius={[4,4,0,0]} />
              <Legend />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Anomalies */}
      <div style={card}>
        <h3 style={{ fontWeight: 700, marginBottom: 16, color: '#2d3748' }}>⚠️ Flagged Anomalies</h3>
        {anomalies.length === 0 ? (
          <div style={{ textAlign: 'center', color: '#a0aec0', padding: '30px 0' }}>No anomalies detected — your spending looks normal! ✅</div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {anomalies.map(a => (
              <div key={a.id} style={{ display: 'flex', alignItems: 'center', gap: 16, padding: '12px 16px', background: '#fff5f5', borderRadius: 10, border: '1px solid #fed7d7' }}>
                <div style={{ fontSize: 22 }}>🚨</div>
                <div style={{ flex: 1 }}>
                  <div style={{ fontWeight: 700, color: '#2d3748' }}>{a.title}</div>
                  <div style={{ fontSize: 12, color: '#a0aec0' }}>{a.category} · {new Date(a.date).toLocaleDateString()}</div>
                </div>
                <div style={{ fontWeight: 800, color: '#e53e3e', fontSize: 16 }}>${a.amount.toFixed(2)}</div>
                <div style={{ fontSize: 11, color: '#fc8181', background: '#fff', padding: '3px 8px', borderRadius: 8, border: '1px solid #fed7d7' }}>
                  score: {(a.anomaly_score * 100).toFixed(0)}%
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
