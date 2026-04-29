import { deployHttp, wrapPayload } from './http'
export const getClusters = () => deployHttp.post('/api/cluster', wrapPayload('cluster'))
export const checkAvailable = ({ gpuCount = 1 }) => deployHttp.post('/api/deploy/check-available', wrapPayload('precheck', { devices: { 'NVIDIA/GPU': Number(gpuCount) } }))
export const createDefaultDeploy = ({ gpuCount = 1, deployType = 'NvidiaInfer', creator = 'unknown' }) => deployHttp.post('/api/deploy/create-default', wrapPayload('deploy', { devices: { 'NVIDIA/GPU': Number(gpuCount) }, deployType, creator }))
export const listDeployments = () => deployHttp.post('/api/deploy/list', wrapPayload('list'))
export const retrieveDeploy = name => deployHttp.post('/api/deploy/retrieve', wrapPayload('retrieve', { name }))
export const resetDeploy = name => deployHttp.post('/api/deploy/reset', wrapPayload('reset', { name }))
export const releaseDeploy = name => deployHttp.post('/api/deploy/release', wrapPayload('release', { name }))
