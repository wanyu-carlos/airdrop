/** API 服务 */
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 项目相关
export const getProjects = () => api.get('/api/projects');
export const getProject = (id) => api.get(`/api/projects/${id}`);
export const createProject = (data) => api.post('/api/projects', data);

// 任务相关
export const getTasks = (params) => api.get('/api/tasks', { params });
export const createTask = (data) => api.post('/api/tasks', data);

// 收益相关
export const getProfits = (params) => api.get('/api/profits', { params });
export const createProfit = (data) => api.post('/api/profits', data);
export const getProfitSummary = () => api.get('/api/profits/summary');

// 里程碑相关
export const getMilestones = (params) => api.get('/api/milestones', { params });
export const createMilestone = (data) => api.post('/api/milestones', data);
export const completeMilestone = (id) => api.patch(`/api/milestones/${id}/complete`);

// 统计相关
export const getStats = () => api.get('/api/stats');

export default api;

