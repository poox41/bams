import { mockGpuMetrics } from '@/stores/mockData'
// 后端暂无显存采集 HTTP 接口：当前先预留统一方法，后续可改为 http.get('/api/gpu-vram/latest')。
export const getGpuMetrics = async () => ({ isMock: true, content: mockGpuMetrics })
