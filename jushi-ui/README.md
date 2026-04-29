# 聚时 NPU/GPU 部署管理系统 Vue 前端

## 运行
```bash
npm install
cp .env.example .env
npm run dev
```

## 对接说明
- 已封装接口：`/api/cluster`、`/api/deploy/*`、`/api/port-list/*`
- 显存采集脚本暂无 HTTP 接口，当前在 `src/api/gpu.js` 预留 `getGpuMetrics()`，后续把 Mock 改成 `http.get('/api/gpu-vram/latest')` 即可。
- Vite 已配置 `/api` 代理，后端地址可在 `.env` 的 `VITE_API_BASE` 修改。
