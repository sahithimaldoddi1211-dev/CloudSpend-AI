import React, { useState, useRef, useEffect } from 'react';
import { ai } from '../api/client';

const SUGGESTIONS = [
  'How much have I spent this month?',
  'What is my top spending category?',
  'Am I over budget?',
  'How many anomalies were detected?',
  'Show me my spending breakdown.',
];

export default function AIPage() {
  const [messages, setMessages] = useState([
    { role: 'assistant', text: "Hi! I'm your CloudSpend AI assistant 🤖 I can answer questions about your spending, budget, anomalies, and more. What would you like to know?" }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState(null);
  const bottomRef = useRef(null);

  useEffect(() => { ai.status().then(r => setStatus(r.data)).catch(() => {}); }, []);
  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth' }); }, [messages]);

  const send = async (question) => {
    const q = question || input.trim();
    if (!q) return;
    setInput('');
    setMessages(m => [...m, { role: 'user', text: q }]);
    setLoading(true);
    try {
      const res = await ai.query(q);
      setMessages(m => [...m, { role: 'assistant', text: res.data.answer }]);
    } catch {
      setMessages(m => [...m, { role: 'assistant', text: 'Sorry, I had trouble reaching the AI. Please try again.' }]);
    } finally { setLoading(false); }
  };

  return (
    <div style={{ padding: 28, maxWidth: 760, margin: '0 auto' }}>
      <div style={{ marginBottom: 16 }}>
        <h1 style={{ fontSize: 22, fontWeight: 800, color: '#1a202c' }}>🤖 AI Assistant</h1>
        {status && (
          <div style={{ marginTop: 8, display: 'flex', gap: 10, flexWrap: 'wrap' }}>
            {Object.entries(status).map(([k, v]) => (
              <span key={k} style={{ fontSize: 11, background: '#f0f4f8', padding: '3px 10px', borderRadius: 10, color: '#4a5568', fontWeight: 600 }}>
                {k.replace(/_/g,' ')}: {v}
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Chat window */}
      <div style={{ background: '#fff', borderRadius: 14, boxShadow: '0 2px 20px rgba(0,0,0,0.1)', overflow: 'hidden', minHeight: 400 }}>
        <div style={{ padding: 20, height: 440, overflowY: 'auto' }}>
          {messages.map((m, i) => (
            <div key={i} style={{ display: 'flex', justifyContent: m.role === 'user' ? 'flex-end' : 'flex-start', marginBottom: 14 }}>
              {m.role === 'assistant' && <div style={{ fontSize: 20, marginRight: 8, marginTop: 2 }}>🤖</div>}
              <div style={{
                maxWidth: '75%',
                padding: '12px 16px',
                borderRadius: m.role === 'user' ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
                background: m.role === 'user' ? 'linear-gradient(135deg, #667eea, #764ba2)' : '#f7fafc',
                color: m.role === 'user' ? '#fff' : '#2d3748',
                fontSize: 14,
                lineHeight: 1.6,
                boxShadow: '0 2px 8px rgba(0,0,0,0.08)',
              }}>
                {m.text}
              </div>
              {m.role === 'user' && <div style={{ fontSize: 20, marginLeft: 8, marginTop: 2 }}>👤</div>}
            </div>
          ))}
          {loading && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: '#a0aec0', fontSize: 13 }}>
              <div style={{ fontSize: 20 }}>🤖</div>
              <div style={{ background: '#f7fafc', padding: '10px 16px', borderRadius: 12 }}>Thinking...</div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        {/* Suggestions */}
        <div style={{ padding: '10px 16px', borderTop: '1px solid #f0f4f8', display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          {SUGGESTIONS.map((s) => (
            <button key={s} onClick={() => send(s)} style={{ fontSize: 11, padding: '4px 12px', borderRadius: 16, border: '1px solid #e2e8f0', background: '#f7fafc', color: '#667eea', cursor: 'pointer', fontWeight: 600, whiteSpace: 'nowrap' }}>
              {s}
            </button>
          ))}
        </div>

        {/* Input */}
        <div style={{ padding: '12px 16px', borderTop: '1px solid #f0f4f8', display: 'flex', gap: 10 }}>
          <input
            style={{ flex: 1, padding: '10px 16px', border: '1px solid #e2e8f0', borderRadius: 24, fontSize: 14, outline: 'none' }}
            placeholder="Ask about your spending..."
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && send()}
            disabled={loading}
          />
          <button onClick={() => send()} disabled={loading || !input.trim()} style={{ padding: '10px 20px', background: 'linear-gradient(135deg, #667eea, #764ba2)', color: '#fff', border: 'none', borderRadius: 24, fontWeight: 700, cursor: 'pointer', fontSize: 14 }}>
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
