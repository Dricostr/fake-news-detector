import api from './api';

export const predictionService = {
  checkNews: async (newsText) => {
    const response = await api.post('/client/check-news', { news_text: newsText });
    return response.data;
  },

  getHistory: async (skip = 0, limit = 20) => {
    const response = await api.get(`/client/history?skip=${skip}&limit=${limit}`);
    return response.data;
  }
};

export const adminService = {
  getAllUsers: async (skip = 0, limit = 50) => {
    const response = await api.get(`/admin/users?skip=${skip}&limit=${limit}`);
    return response.data;
  },

  getAllPredictions: async (skip = 0, limit = 50) => {
    const response = await api.get(`/admin/predictions?skip=${skip}&limit=${limit}`);
    return response.data;
  },

  getStats: async () => {
    const response = await api.get('/admin/stats');
    return response.data;
  }
};

export default predictionService;