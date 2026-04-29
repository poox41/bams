package task

import (
	"context"
	"dap-scheduler/internal/dao/task"
	"dap-scheduler/internal/global"
	task2 "dap-scheduler/internal/model/task"
	"dap-scheduler/internal/pkg/k8sresource"
	"dap-scheduler/pkg/k8sclient"

	v1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

var k8sServiceService = &K8sServiceService{}

func GetK8sServiceService() *K8sServiceService {
	return k8sServiceService
}

// K8sServiceService 用于操作K8S Service资源的服务
type K8sServiceService struct {
}

func (service K8sServiceService) DeleteByTaskId(taskId string) error {
	taskInfo, err := task.GetTaskDao().FindByTaskId(taskId)
	if err != nil {
		return err
	}
	if !taskInfo.EnableService {
		global.Logger.Warn("taskId:" + taskId + " service not set")
		return nil
	}
	return k8sresource.DeleteK8sService(taskInfo.Namespace, *taskInfo.ServiceName)
}

func (service K8sServiceService) K8sServiceStatus(taskId string) (*task2.ServiceStatus, error) {
	taskEntity, err := task.GetTaskDao().FindByTaskId(taskId)
	if err != nil {
		return nil, err
	}
	if !taskEntity.EnableService {
		return nil, nil
	}
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return nil, err
	}
	serviceInfo, err := client.CoreV1().Services(taskEntity.Namespace).Get(context.TODO(), *taskEntity.ServiceName, v1.GetOptions{})
	if err != nil {
		return nil, err
	}
	portStatus := make([]task2.ServicePortStatus, len(serviceInfo.Spec.Ports))
	for i, port := range serviceInfo.Spec.Ports {
		portStatus[i] = task2.ServicePortStatus{
			NodePort:   port.NodePort,
			Port:       port.Port,
			TargetPort: port.TargetPort.IntVal,
		}
	}
	return &task2.ServiceStatus{
		ClusterIP: &serviceInfo.Spec.ClusterIP,
		Ports:     portStatus,
	}, nil
}
