import axios from 'axios'
import { ElMessage } from 'element-plus'

const http = axios.create({
  baseURL: '/api',
  timeout: 120000,
})

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

http.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const msg = error.response?.data?.message || error.response?.data?.detail || '请求失败'
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    } else {
      ElMessage.error(msg)
    }
    return Promise.reject(error)
  }
)

const api = {
  user: {
    register: (data) => http.post('/users/register/', data),
    login: (data) => http.post('/users/login/', data),
    getProfile: () => http.get('/users/profile/'),
    updateProfile: (data) => http.put('/users/profile/', data),
    uploadAvatar: (data) => http.post('/users/avatar/', data),
    changePassword: (data) => http.post('/users/change-password/', data),
    applyDeveloper: (data) => http.post('/users/developer/apply/', data),
    getApplications: () => http.get('/users/developer/apply/'),
    getUsers: (params) => http.get('/users/manage/', { params }),
    updateUserStatus: (id, data) => http.put(`/users/manage/${id}/status/`, data),
    getDevApplications: (params) => http.get('/users/developer/applications/', { params }),
    reviewApplication: (id, data) => http.put(`/users/developer/applications/${id}/`, data),
  },
  cases: {
    getPublicList: (params) => http.get('/cases/public/', { params }),
    getPublicDetail: (id) => http.get(`/cases/public/${id}/`),
    getManageList: (params) => http.get('/cases/manage/', { params }),
    create: (data) => http.post('/cases/manage/', data),
    getDetail: (id) => http.get(`/cases/manage/${id}/`),
    update: (id, data) => http.put(`/cases/manage/${id}/`, data),
    remove: (id) => http.delete(`/cases/manage/${id}/`),
    audit: (id, data) => http.put(`/cases/audit/${id}/`, data),
    getFavorites: (params) => http.get('/cases/favorites/', { params }),
    addFavorite: (data) => http.post('/cases/favorites/', data),
    removeFavorite: (data) => http.delete('/cases/favorites/', { data }),
  },
  prompts: {
    getPublicList: (params) => http.get('/prompts/public/', { params }),
    getPublicDetail: (id) => http.get(`/prompts/public/${id}/`),
    getManageList: (params) => http.get('/prompts/manage/', { params }),
    create: (data) => http.post('/prompts/manage/', data),
    getDetail: (id) => http.get(`/prompts/manage/${id}/`),
    update: (id, data) => http.put(`/prompts/manage/${id}/`, data),
    remove: (id) => http.delete(`/prompts/manage/${id}/`),
    audit: (id, data) => http.put(`/prompts/audit/${id}/`, data),
    use: (id) => http.post(`/prompts/use/${id}/`),
    getEvaluations: (id) => http.get(`/prompts/evaluations/${id}/`),
    addEvaluation: (id, data) => http.post(`/prompts/evaluations/${id}/`, data),
  },
  proofs: {
    generate: (data) => http.post('/proofs/generate/', data),
    validate: (data) => http.post('/proofs/validate/', data),
    getHistory: (params) => http.get('/proofs/history/', { params }),
    getValidations: (params) => http.get('/proofs/validations/', { params }),
    getAnalytics: () => http.get('/proofs/analytics/'),
    getTaskStatus: (taskType, taskId) => http.get(`/proofs/task-status/${taskType}/${taskId}/`),
  },
  notes: {
    getList: (params) => http.get('/notes/', { params }),
    create: (data) => http.post('/notes/', data),
    update: (id, data) => http.put(`/notes/${id}/`, data),
    remove: (id) => http.delete(`/notes/${id}/`),
    getCaseNotes: (caseId) => http.get(`/notes/case/${caseId}/`),
  },
  system: {
    getDashboard: () => http.get('/system/dashboard/'),
    getAuditLogs: (params) => http.get('/system/audit-logs/', { params }),
    upload: (data) => http.post('/system/upload/', data),
    semanticSearch: (params) => http.get('/system/semantic-search/', { params }),
  },
  datasets: {
    getList: () => http.get('/datasets/'),
    create: (data) => http.post('/datasets/', data),
    getDetail: (id) => http.get(`/datasets/${id}/`),
    remove: (id) => http.delete(`/datasets/${id}/`),
    addItem: (id, data) => http.post(`/datasets/${id}/items/`, data),
    updateItem: (id, itemId, data) => http.put(`/datasets/${id}/items/${itemId}/`, data),
    removeItem: (id, itemId) => http.delete(`/datasets/${id}/items/${itemId}/`),
    importItems: (id, data) => http.post(`/datasets/${id}/import/`, data),
    seedData: (id) => http.post(`/datasets/${id}/seed/`),
    getTrainingJobs: () => http.get('/datasets/training-jobs/'),
    createTrainingJob: (data) => http.post('/datasets/training-jobs/', data),
    getTrainingJob: (id) => http.get(`/datasets/training-jobs/${id}/`),
    removeTrainingJob: (id) => http.delete(`/datasets/training-jobs/${id}/`),
    startTraining: (id) => http.post(`/datasets/training-jobs/${id}/start/`),
  },
}

export default api
