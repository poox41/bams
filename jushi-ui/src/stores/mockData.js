export const mockGpuMetrics = { time:'2026-04-27 14:20:00', level:'绿色', running:2, totalGpu:2, ratio:8.26, used:3.47, total:42.04, node:'node-gpu-01', remark:'当前显存使用平稳', gpuRows:[{index:1,detail:'总21.02GiB / 已用1.74GiB / 8.27%'},{index:2,detail:'总21.02GiB / 已用1.73GiB / 8.23%'}] }
export const mockDeployments = [
 { name:'nvidia-cuda-a8f21c', deployType:'NvidiaInfer', creator:'alice', createdAt:'2026-04-03 10:00:00', gpu:1, gpuType:'NVIDIA/GPU', status:'Running', log_path:'/workspace/Alg/log/nvidia-cuda-a8f21c', ports:[{name:'tcp-8018',port:30318},{name:'tcp-8019',port:35122}]},
 { name:'nvidia-cuda-b7d93e', deployType:'NvidiaInfer', creator:'unknown', createdAt:'2026-04-03 10:05:00', gpu:2, gpuType:'NVIDIA/GPU', status:'Pending', log_path:'/workspace/Alg/log/nvidia-cuda-b7d93e', ports:[{name:'tcp-8018',port:30418},{name:'tcp-8019',port:35220}]}
]
export const mockPorts = [
 {id:'f3b8d5e1c6f54e0eb8f4f2f4b9f2a123',port:50055,remark:'web api',created_at:'2026-04-03 10:00:00',updated_at:'2026-04-03 10:00:00'},
 {id:'a2c4f9b1c6f54e0eb8f4f2f4b9f2b456',port:55055,remark:'grpc',created_at:'2026-04-03 10:00:00',updated_at:'2026-04-03 10:05:00'}
]
