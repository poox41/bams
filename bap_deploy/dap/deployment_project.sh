# 初始化 ImagePullSecret
# 后端
# namespace default dap-system
kubectl apply -f dap-server.yaml  -n dap-system
kubectl apply -f dap-scheduler.yaml  -n dap-system
kubectl apply -f dap-predict-proxy.yaml  -n dap-system

# 前端
kubectl apply -f dap-gateway.yaml  -n dap-system
kubectl apply -f dap-visual.yaml  -n dap-system
kubectl apply -f dap-console.yaml  -n dap-system
kubectl apply -f dap-complat.yaml  -n dap-system
kubectl apply -f dap-com-video-frame.yaml  -n dap-system
kubectl apply -f dap-com-mark.yaml  -n dap-system
kubectl apply -f dap-com-imgenhance.yaml  -n dap-system
kubectl apply -f dap-com-batch-imgenhance.yaml -n dap-system
kubectl apply -f dap-license.yaml -n dap-system
