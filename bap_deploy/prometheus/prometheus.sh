#!/bin/bash
kubectl apply -f prometheus-rbac.yml -n dap-system
kubectl apply -f config-map.yaml -n dap-system
#kubectl apply -f node-exporter-daemonset.yaml -n dap-system
kubectl apply -f cpu-node-exporter-daemonset.yaml -n dap-system
kubectl apply -f gpu-node-exporter-daemonset.yaml -n dap-system
kubectl apply -f job-exporter-daemonset.yaml -n dap-system
kubectl apply -f prometheus-deployment.yaml -n dap-system
kubectl apply -f prometheus-service.yaml -n dap-system
