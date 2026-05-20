import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({ baseURL: API_URL });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (r) => r,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(err);
  }
);

export const auth = {
  register: (data) => api.post('/api/auth/register', data),
  login: (data) => api.post('/api/auth/login', data),
  me: () => api.get('/api/auth/me'),
  updateBudget: (budget) => api.put('/api/auth/budget', { monthly_budget: budget }),
};

export const expenses = {
  list: (params) => api.get('/api/expenses/', { params }),
  create: (data) => api.post('/api/expenses/', data),
  update: (id, data) => api.put(`/api/expenses/${id}`, data),
  delete: (id) => api.delete(`/api/expenses/${id}`),
};

export const analytics = {
  summary: () => api.get('/api/analytics/summary'),
  forecast: () => api.get('/api/analytics/forecast'),
  trends: () => api.get('/api/analytics/trends'),
  anomalies: () => api.get('/api/analytics/anomalies'),
};

export const ai = {
  query: (question) => api.post('/api/ai/query', { question }),
  status: () => api.get('/api/ai/status'),
};

export default api;
