import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  if (typeof window !== 'undefined') {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      if (typeof window !== 'undefined') {
        localStorage.removeItem('token');
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  register: (data: { email: string; password: string; full_name: string }) =>
    api.post('/api/auth/register', data),

  login: (data: { email: string; password: string }) =>
    api.post('/api/auth/login', data),

  getMe: () => api.get('/api/auth/me'),
};

export const faceAPI = {
  register: (image: string) =>
    api.post('/api/face/register', { image }),

  getStatus: () =>
    api.get('/api/face/status'),

  verify: (image: string) =>
    api.post('/api/face/verify', { image }),

  getHistory: () =>
    api.get('/api/face/verification-history'),
};

export const lectureAPI = {
  list: () =>
    api.get('/api/lectures/'),

  get: (id: number) =>
    api.get(`/api/lectures/${id}`),

  access: (id: number, image: string) =>
    api.post(`/api/lectures/${id}/access`, { image }),
};

export default api;
