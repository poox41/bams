package order

import (
	"context"
	"dap-scheduler/config"
	"dap-scheduler/internal/model/task"
	"dap-scheduler/internal/pkg/util/k8s/cpu"
	"dap-scheduler/internal/pkg/util/k8s/units"
	"dap-scheduler/pkg/k8sclient"
	"encoding/json"
	"errors"
	"strconv"

	v1 "k8s.io/api/core/v1"
	"k8s.io/apimachinery/pkg/api/resource"
	metaV1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

const (
	requestsMemoryField = "requests.memory"
	requestsCpuField    = "requests.cpu"
	requestsGpu         = "requests.nvidia.com/gpu"
	requestsIluvatarGpu = "requests.iluvatar.ai/vcuda-memory"
)

func getRequestsMemoryBytes(container *v1.Container) (uint64, error) {
	requestsMemory := container.Resources.Requests.Name(v1.ResourceMemory, resource.BinarySI).String()
	memoryBytes, err := units.ToBytes(requestsMemory)
	if err != nil {
		return 0, err
	}
	return memoryBytes, nil
}

func getRequestsCpuMill(container *v1.Container) (uint64, error) {
	requestsCpu := container.Resources.Requests.Name(v1.ResourceCPU, resource.BinarySI).String()
	mill, err := cpu.ToMill(requestsCpu)
	if err != nil {
		return 0, nil
	}
	return mill, err
}

func getRequestsGpuNum(container *v1.Container) (uint64, error) {
	gpuQ := container.Resources.Requests.Name(task.IluvatarGpu, resource.BinarySI)
	if gpuQ == nil {
		return 0, nil
	}
	numStr := gpuQ.String()
	num, err := strconv.Atoi(numStr)
	if err != nil {
		return 0, err
	}
	return uint64(num), nil
}

// getQuotaFreeResource 从quota中获取此quota剩余的内存和CPU剩余量
func getQuotaFreeResource(quota *v1.ResourceQuota) (uint64, uint64, uint64) {
	hardMemoryStr := quota.Status.Hard.Name(requestsMemoryField, resource.BinarySI).String()
	hardMemoryBytes, _ := units.ToBytes(hardMemoryStr)

	hardCpuStr := quota.Status.Hard.Name(requestsCpuField, resource.BinarySI).String()
	hardCpuMill, _ := cpu.ToMill(hardCpuStr)

	var hardGpuNum uint64 = 0
	if gpuNumStr := quota.Status.Hard.Name(requestsIluvatarGpu, resource.BinarySI); gpuNumStr != nil {
		if num, err := strconv.Atoi(gpuNumStr.String()); err == nil {
			hardGpuNum = uint64(num)
		}
	}

	usedMemoryStr := quota.Status.Used.Name(requestsMemoryField, resource.BinarySI).String()
	usedMemoryBytes, _ := units.ToBytes(usedMemoryStr)

	usedRequestCpuStr := quota.Status.Used.Name(requestsCpuField, resource.BinarySI).String()
	usedRequestCpuMill, _ := cpu.ToMill(usedRequestCpuStr)

	var usedGpuNum uint64 = 0
	if gpuNumStr := quota.Status.Used.Name(requestsIluvatarGpu, resource.BinarySI); gpuNumStr != nil {
		if num, err := strconv.Atoi(gpuNumStr.String()); err == nil {
			usedGpuNum = uint64(num)
		}
	}

	return hardMemoryBytes - usedMemoryBytes, hardCpuMill - usedRequestCpuMill, hardGpuNum - usedGpuNum
}

// 获取指定namespaces的ResourceQuota资源
func namespaceResourceQuota(namespace string) (*v1.ResourceQuota, error) {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return nil, err
	}
	list, err := client.CoreV1().ResourceQuotas(namespace).List(context.TODO(), metaV1.ListOptions{})
	if err != nil {
		return nil, err
	}
	for _, item := range list.Items {
		if item.Name == config.ResourceQuotaName {
			return &item, nil
		}
	}
	return nil, errors.New("can not found ResourceQuota('" + config.ResourceQuotaName + "') in '" + namespace + "'")
}

func checkNodesResource(requestResource *ResourceInfo) error {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	nodes, err := client.CoreV1().Nodes().List(context.TODO(), metaV1.ListOptions{})
	if err != nil {
		return err
	}
	canScheduleNodes := filterScheduleNodes(nodes)
	for _, node := range canScheduleNodes {
		var cpuEnough, memoryEnough, gpuEnough bool
		nodeRequests, err := NodeRequests(client, &node, "")
		if err != nil {
			return err
		}
		nodeStatus := node.Status
		// CPU
		cpuAllocatableMill := nodeStatus.Allocatable.Cpu().MilliValue()
		nodeCpuRequestQ := nodeRequests[v1.ResourceCPU]
		nodeCpuRequestMill := nodeCpuRequestQ.MilliValue()
		i := int64(requestResource.CpuMill)
		free := cpuAllocatableMill - nodeCpuRequestMill
		if i <= free {
			cpuEnough = true
		}
		// Memory
		allocatableMemoryBytes, err := units.ToBytes(nodeStatus.Allocatable.Memory().String())
		if err != nil {
			return err
		}
		nodeMemoryRequestQ := nodeRequests[v1.ResourceMemory]
		nodeMemoryRequestBytes, err := units.ToBytes(nodeMemoryRequestQ.String())
		if err != nil {
			return err
		}
		if requestResource.MemoryBytes <= (allocatableMemoryBytes - nodeMemoryRequestBytes) {
			memoryEnough = true
		}

		// GPU
		if requestResource.GpuNum > 0 {
			gpuQ := nodeStatus.Allocatable.Name(task.IluvatarGpu, resource.BinarySI)
			if gpuQ == nil {
				gpuEnough = false
			}
			allocatableGpuNum, err := strconv.Atoi(gpuQ.String())
			if err != nil {
				return err
			}
			nodeGpuRequestNumQ, ok := nodeRequests[task.IluvatarGpu]
			if !ok {
				gpuEnough = false
			}
			nodeGpuRequestNum, err := strconv.Atoi(nodeGpuRequestNumQ.String())
			if err != nil {
				return err
			}
			if requestResource.GpuNum <= uint64(allocatableGpuNum-nodeGpuRequestNum) {
				gpuEnough = true
			}
		} else {
			gpuEnough = true
		}
		if cpuEnough && memoryEnough && gpuEnough {
			return nil
		}
	}
	return errors.New("there is no enough resource in any node")
}

func filterScheduleNodes(nodes *v1.NodeList) []v1.Node {
	var canScheduleNodes []v1.Node
	for _, node := range nodes.Items {
		var canSchedule = true
		for _, taint := range node.Spec.Taints {
			if taint.Effect == v1.TaintEffectNoSchedule {
				canSchedule = false
			}
		}
		if canSchedule {
			canScheduleNodes = append(canScheduleNodes, node)
		}
	}
	return canScheduleNodes
}

func createK8sService(namespace string, k8sRequestJson string) error {
	var request v1.Service
	if err := json.Unmarshal([]byte(k8sRequestJson), &request); err != nil {
		return err
	}
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	if _, err := client.CoreV1().Services(namespace).Create(context.TODO(), &request, metaV1.CreateOptions{}); err != nil {
		return err
	}
	return nil
}

type ResourceInfo struct {
	CpuMill     uint64
	MemoryBytes uint64
	GpuNum      uint64
}
