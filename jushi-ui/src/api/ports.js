import { portHttp } from './http'
export const listBlockedPorts = () => portHttp.get('/api/port-list/list')
export const addBlockedPort = data => portHttp.post('/api/port-list/add', data)
export const updateBlockedPort = (id, data) => portHttp.put(`/api/port-list/update/${id}`, data)
export const deleteBlockedPort = id => portHttp.delete(`/api/port-list/delete/${id}`)
export const resolveBlockedPorts = () => portHttp.get('/api/port-list/resolve')
