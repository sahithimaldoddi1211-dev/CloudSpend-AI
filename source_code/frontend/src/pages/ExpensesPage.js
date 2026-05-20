import React, { useEffect, useState } from 'react';
import { expenses as expenseApi } from '../api/client';

const CATEGORIES = ['housing', 'food', 'transport', 'tuition', 'entertainment', 'healthcare', 'clothing', 'other'];
const CAT_ICONS = { housing: '🏠', food: '🍔', transport: '🚗', tuition: '🎓', entertainment: '🎬', healthcare: '💊', clothing: '👕', other: '📦' };

const card = { background: '#fff', borderRadius: 12, padding: 24, boxShadow: '0 2px 12px rgba(0,0,0,0.08)' };
const inputStyle = { width: '100%', padding: '9px 13px', border: '1px solid #e2e8f0', borderRadius: 8, fontSize: 14, outline: 'none', marginBottom: 12 };

export default function ExpensesPage() {
  const [list, setList] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ title: '', amount: '', category: 'food', date: '', notes: '' });
  const [submitting, setSubmitting] = useState(false);
  const [filter, setFilter] = useState('');

  const load = () => expenseApi.list().then(r => setList(r.data)).finally(() => setLoading(false));
  useEffect(() => { load(); }, []);

  const set = (k) => (e) => setForm(f => ({ ...f, [k]: e.target.value }));

  const submit = async () => {
    if (!form.title || !form.amount) return alert('Title and amount are required.');
    setSubmitting(true);
    try {
      await expenseApi.create({ ...form, amount: parseFloat(form.amount), date: form.date || undefined });
      setForm({ title: '', amount: '', category: 'food', date: '', notes: '' });
      setShowForm(false);
      load();
    } catch (err) {
      alert(err.response?.data?.detail || 'Error adding expense');
    } finally { setSubmitting(false); }
  };

  const del = async (id) => {
    if (!window.confirm('Delete this expense?')) return;
    await expenseApi.delete(id);
    load();
  };

  const filtered = filter ? list.filter(e => e.category === filter) : list;

  return (
    <div style={{ padding: 28, maxWidth: 900, margin: '0 auto' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
        <h1 style={{ fontSize: 22, fontWeight: 800, color: '#1a202c' }}>💳 Expenses</h1>
        <button onClick={() => setShowForm(v => !v)} style={{ padding: '9px 20px', background: '#667eea', color: '#fff', border: 'none', borderRadius: 8, fontWeight: 700, cursor: 'pointer', fontSize: 14 }}>
          {showForm ? '✕ Cancel' : '+ Add Expense'}
        </button>
      </div>

      {showForm && (
        <div style={{ ...card, marginBottom: 20, borderLeft: '4px solid #667eea' }}>
          <h3 style={{ fontWeight: 700, marginBottom: 16, color: '#2d3748' }}>New Expense</h3>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0 16px' }}>
            <div>
              <label style={{ fontSize: 12, fontWeight: 600, color: '#4a5568' }}>Title *</label>
              <input style={inputStyle} placeholder="e.g. Grocery run" value={form.title} onChange={set('title')} />
            </div>
            <div>
              <label style={{ fontSize: 12, fontWeight: 600, color: '#4a5568' }}>Amount ($) *</label>
              <input style={inputStyle} type="number" placeholder="0.00" value={form.amount} onChange={set('amount')} />
            </div>
            <div>
              <label style={{ fontSize: 12, fontWeight: 600, color: '#4a5568' }}>Category</label>
              <select style={inputStyle} value={form.category} onChange={set('category')}>
                {CATEGORIES.map(c => <option key={c} value={c}>{CAT_ICONS[c]} {c}</option>)}
              </select>
            </div>
            <div>
              <label style={{ fontSize: 12, fontWeight: 600, color: '#4a5568' }}>Date</label>
              <input style={inputStyle} type="date" value={form.date} onChange={set('date')} />
            </div>
          </div>
          <label style={{ fontSize: 12, fontWeight: 600, color: '#4a5568' }}>Notes (optional)</label>
          <input style={inputStyle} placeholder="Any notes..." value={form.notes} onChange={set('notes')} />
          <button onClick={submit} disabled={submitting} style={{ padding: '10px 24px', background: '#667eea', color: '#fff', border: 'none', borderRadius: 8, fontWeight: 700, cursor: 'pointer' }}>
            {submitting ? 'Saving...' : 'Save Expense'}
          </button>
        </div>
      )}

      {/* Filter */}
      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: 16 }}>
        <button onClick={() => setFilter('')} style={{ padding: '5px 14px', borderRadius: 20, border: '1px solid #e2e8f0', background: !filter ? '#667eea' : '#fff', color: !filter ? '#fff' : '#4a5568', cursor: 'pointer', fontSize: 12, fontWeight: 600 }}>All</button>
        {CATEGORIES.map(c => (
          <button key={c} onClick={() => setFilter(c === filter ? '' : c)} style={{ padding: '5px 14px', borderRadius: 20, border: '1px solid #e2e8f0', background: filter === c ? '#667eea' : '#fff', color: filter === c ? '#fff' : '#4a5568', cursor: 'pointer', fontSize: 12, fontWeight: 600 }}>
            {CAT_ICONS[c]} {c}
          </button>
        ))}
      </div>

      {loading ? <div style={{ textAlign: 'center', padding: 40, color: '#aaa' }}>Loading...</div> : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          {filtered.length === 0 && <div style={{ ...card, textAlign: 'center', color: '#aaa', padding: 40 }}>No expenses found.</div>}
          {filtered.map(e => (
            <div key={e.id} style={{ ...card, display: 'flex', alignItems: 'center', gap: 16, padding: '14px 20px', borderLeft: e.is_anomaly ? '4px solid #e53e3e' : '4px solid #e2e8f0' }}>
              <div style={{ fontSize: 24 }}>{CAT_ICONS[e.category] || '📦'}</div>
              <div style={{ flex: 1 }}>
                <div style={{ fontWeight: 700, color: '#2d3748', fontSize: 15 }}>
                  {e.title}
                  {e.is_anomaly && <span style={{ marginLeft: 8, background: '#fff5f5', color: '#e53e3e', fontSize: 11, padding: '2px 8px', borderRadius: 10, border: '1px solid #fed7d7', fontWeight: 600 }}>⚠️ Anomaly</span>}
                </div>
                <div style={{ fontSize: 12, color: '#a0aec0', marginTop: 2 }}>
                  {e.category} · {new Date(e.date).toLocaleDateString()}
                  {e.notes && ` · ${e.notes}`}
                </div>
              </div>
              <div style={{ fontSize: 18, fontWeight: 800, color: e.is_anomaly ? '#e53e3e' : '#2d3748' }}>${e.amount.toFixed(2)}</div>
              <button onClick={() => del(e.id)} style={{ background: '#fff5f5', border: '1px solid #fed7d7', color: '#e53e3e', borderRadius: 6, padding: '4px 10px', cursor: 'pointer', fontSize: 13 }}>🗑</button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
