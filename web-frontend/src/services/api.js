import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests if available
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Token ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Dataset API
export const uploadDataset = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post('/datasets/upload/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const getDatasets = async () => {
  const response = await api.get('/datasets/');
  return response.data;
};

export const getDataset = async (id) => {
  const response = await api.get(`/datasets/${id}/`);
  return response.data;
};

export const getDatasetSummary = async (id) => {
  const response = await api.get(`/datasets/${id}/summary/`);
  return response.data;
};

export const getDatasetChartData = async (id) => {
  const response = await api.get(`/datasets/${id}/chart_data/`);
  return response.data;
};

export const downloadPDF = async (id) => {
  const response = await api.get(`/datasets/${id}/download_pdf/`, {
    responseType: 'blob',
  });
  return response.data;
};

export const getHistory = async () => {
  const response = await api.get('/datasets/history/');
  return response.data;
};

// Auth API
export const register = async (username, password, email) => {
  const response = await api.post('/auth/register/', {
    username,
    password,
    email,
  });
  return response.data;
};

export const login = async (username, password) => {
  const response = await api.post('/auth/login/', {
    username,
    password,
  });
  return response.data;
};

export const logout = async () => {
  const response = await api.post('/auth/logout/');
  localStorage.removeItem('token');
  return response.data;
};

export default api;
