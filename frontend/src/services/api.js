import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Devices
export const getDevices = (params) => api.get('/devices', { params })
export const getDevice = (deviceId) => api.get(`/devices/${deviceId}`)
export const createDevice = (data) => api.post('/devices', data)
export const updateDevice = (deviceId, data) => api.put(`/devices/${deviceId}`, data)
export const deleteDevice = (deviceId) => api.delete(`/devices/${deviceId}`)
export const sendDeviceCommand = (deviceId, command, parameters) =>
  api.post(`/devices/${deviceId}/command`, { command, parameters })

// Automations
export const getAutomations = () => api.get('/automations')
export const getAutomation = (id) => api.get(`/automations/${id}`)
export const createAutomation = (data) => api.post('/automations', data)
export const updateAutomation = (id, data) => api.put(`/automations/${id}`, data)
export const deleteAutomation = (id) => api.delete(`/automations/${id}`)
export const triggerAutomation = (id) => api.post(`/automations/${id}/trigger`)

// Scenes
export const getScenes = () => api.get('/scenes')
export const getScene = (id) => api.get(`/scenes/${id}`)
export const createScene = (data) => api.post('/scenes', data)
export const updateScene = (id, data) => api.put(`/scenes/${id}`, data)
export const deleteScene = (id) => api.delete(`/scenes/${id}`)
export const activateScene = (id) => api.post(`/scenes/${id}/activate`)

// Events
export const getEvents = (params) => api.get('/events', { params })

// Health
export const getHealth = () => api.get('/health', { baseURL: 'http://localhost:8000' })

export default api
