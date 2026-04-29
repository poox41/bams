import axios from 'axios'

export const deployHttp = axios.create({
  baseURL: import.meta.env.DEV ? '' : import.meta.env.VITE_DEPLOY_API_BASE,
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' }
})

export const portHttp = axios.create({
  baseURL: import.meta.env.DEV ? '' : import.meta.env.VITE_PORT_API_BASE,
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' }
})

const onSuccess = res => res.data
const onError = err => Promise.reject(err?.response?.data || err)

deployHttp.interceptors.response.use(onSuccess, onError)
portHttp.interceptors.response.use(onSuccess, onError)

export const wrapPayload = (context, content = {}) => ({
  msg_id: `${context}-${Date.now()}`,
  serial: `web-${Date.now()}`,
  context,
  content
})