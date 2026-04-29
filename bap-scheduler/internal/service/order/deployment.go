package order

import (
	order2 "dap-scheduler/internal/dao/order"
	"dap-scheduler/internal/dao/task"
	"dap-scheduler/internal/global"
	order "dap-scheduler/internal/model/task"
	"dap-scheduler/internal/pkg/k8sresource"
	"dap-scheduler/internal/pkg/util"
	task2 "dap-scheduler/internal/service/task"
	"encoding/json"
	"strconv"
	"time"

	"github.com/pkg/errors"
	v1 "k8s.io/api/apps/v1"
)

func processDeployment(orderId uint, taskId string, orderType string, requestData string) {
	var status order.OrderResult
	defer func() {
		defer func() {
			r := recover()
			if r == nil && status.Status != "" {
				return
			}

			// painc错误和状态为空(没有异常状态，通常为需要轮训的意思)则代表都要对此记录进行下一次轮训
			if r != nil {
				global.Logger.Error("process deployment task failed,taskId:" + taskId + "." + util.RecoverInfo(r))
			} else {
				global.Logger.Info("process deployment task again,taskId:" + taskId + ". " + string(status.Err.Error()))
			}

			if err := order2.GetTaskOrderDao().FreeOrder(orderId, taskId, time.Now().Add(30*time.Second)); err != nil {
				global.Logger.Error("释放Order失败: " + " .taskId: " + taskId + " " + err.Error())
			}
		}()
	}()
	status = handleDeployment(orderId, taskId, orderType)

	// 默认是等待创建
	s := order.DeploymentWaiting
	msg := ""

	if status.Status == order.OrderFailed {
		// 修改task记录
		s = order.DeploymentFailed
		msg = status.Err.Error()
	} else if status.Status == order.OrderSuccess {
		// 成功了则修改状态
		s = order.DeploymentCreating
		msg = "deployment is creating"
	} else {
		// 其他状态则只做msg的记录
		if status.Err != nil {
			msg = status.Err.Error()
		}
	}

	updateErr := task.GetDeploymentTaskDao().UpdateStatus(taskId, s, []order.DeploymentStatus{order.DeploymentWaiting}, msg)
	if updateErr != nil {
		panic(updateErr)
	} else {
		// 发起一次回调，不需要考虑失败问题
		if err := task2.GetCallBackService().StatusCall(taskId, string(order.DeploymentFailed), string(s)); err != nil {
			global.Logger.Error(err.Error())
		}
	}

	// 成功状态
	err := order2.GetTaskOrderDao().FinishTask(taskId)
	if err != nil {
		panic(err)
	}
}

func handleDeployment(orderId uint, taskId string, orderType string) (status order.OrderResult) {
	err := order2.GetTaskOrderDao().ProcessingOrder(orderId, taskId)
	if err != nil {
		status.Err = err
		return
	}
	taskInfo, err := task.GetTaskDao().FindByTaskId(taskId)
	if err != nil {
		status.Err = err
		status.Status = order.OrderFailed
		return
	}
	deploymentTask, err := task.GetDeploymentTaskDao().FindByTaskId(taskId)
	if err != nil {
		status.Err = err
		status.Status = order.OrderFailed
		return
	}
	requestDataJson := deploymentTask.JsonData
	var deploymentRequest v1.Deployment
	err = json.Unmarshal([]byte(requestDataJson), &deploymentRequest)
	if err != nil {
		status.Err = errors.Wrap(err, "deployment task data err")
		status.Status = order.OrderFailed
		return
	}
	// TODO check param legal
	quota, err := namespaceResourceQuota(taskInfo.Namespace)
	if err != nil {
		status.Err = err
		status.Status = order.OrderFailed
		return
	}
	// 计算k8s中的空余资源, 和资源有关的错误不做处理
	requestResources, err := getDeploymentRequestResources(&deploymentRequest)
	if err != nil {
		status.Err = err
		return
	}
	freeMemBytes, freeCpuMills, freeGpuNum := getQuotaFreeResource(quota)
	if freeMemBytes < requestResources.MemoryBytes {
		needMemoryKb := strconv.FormatUint((requestResources.MemoryBytes-freeMemBytes)/1024, 10)
		_ = task.GetJobTaskDao().UpdateStatusInfo(taskId, "need "+needMemoryKb+"KiB memory in ResourceQuota")
		status.Err = errors.New("there is no enough memory to create task")
		status.Status = order.OrderFailed
		return
	}
	if freeCpuMills < requestResources.CpuMill {
		needCpuMill := strconv.FormatUint(requestResources.CpuMill-freeCpuMills, 10)
		_ = task.GetJobTaskDao().UpdateStatusInfo(taskId, "need "+needCpuMill+"m cpu in ResourceQuota")
		status.Err = errors.New("there is no enough cpu to create task")
		status.Status = order.OrderFailed
		return
	}
	if freeGpuNum < requestResources.GpuNum {
		needGpuNum := strconv.FormatUint(requestResources.GpuNum-freeGpuNum, 10)
		_ = task.GetJobTaskDao().UpdateStatusInfo(taskId, "need "+needGpuNum+" gpu in ResourceQuota")
		status.Err = errors.New("there is no enough gpu to create task")
		status.Status = order.OrderFailed
		return
	}
	if err := checkNodesResource(requestResources); err != nil {
		// _ = task.GetJobTaskDao().UpdateStatusInfo(taskId, err.Error())
		status.Err = err
		return
	}

	// 开始创建k8资源
	// 创建Service
	if taskInfo.EnableSecret && orderType == order.CREATE {
		if err = k8sresource.CreateK8sSecret(taskInfo.Namespace, *taskInfo.SecretInfo); err != nil {
			global.Logger.Error("create k8s secret failed,k8s error info:" + err.Error())
			status.Err = err
			status.Status = order.OrderFailed
			return
		}
		defer func() {
			// 创建不成功删除资源
			if status.Status == order.OrderFailed {
				err := k8sresource.DeleteK8sSecret(taskInfo.Namespace, *taskInfo.SecretName)
				if err != nil {
					global.Logger.Error("delete k8s secret failed, k8s error info:" + err.Error())
				}
			}
		}()
	}

	// 创建Service
	if taskInfo.EnableService && orderType == order.CREATE {
		if err := k8sresource.CreateK8sService(taskInfo.Namespace, *taskInfo.ServiceInfo); err != nil {
			global.Logger.Error("create k8s deployment service failed,k8s error info:" + err.Error())
			status.Err = err
			status.Status = order.OrderFailed
			return
		}
		defer func() {
			// 创建不成功删除资源
			if status.Status == order.OrderFailed {
				err := k8sresource.DeleteK8sService(taskInfo.Namespace, *taskInfo.ServiceName)
				if err != nil {
					global.Logger.Error("delete k8s service failed, k8s error info:" + err.Error())
				}
			}
		}()
	}
	// 开始部署Deployment
	if orderType == order.CREATE {
		if err = k8sresource.CreateK8sDeployment(taskInfo.Namespace, &deploymentRequest); err != nil {
			global.Logger.Error("create k8s deployment failed,k8s info:" + err.Error())
			status.Err = err
			status.Status = order.OrderFailed
			return
		}
	} else if orderType == order.RESTART {
		var dp v1.Deployment
		if err := json.Unmarshal([]byte(deploymentTask.JsonData), &dp); err != nil {
			global.Logger.Error("create k8s deployment failed,k8s info:" + err.Error())
			status.Err = err
			status.Status = order.OrderFailed
			return
		}
		if err = k8sresource.RestartDeployment(taskInfo.Namespace, deploymentTask.AppName, dp.Spec.Replicas); err != nil {
			global.Logger.Error("restart k8s deployment failed,k8s info:" + err.Error())
			status.Err = err
			status.Status = order.OrderFailed
			return
		}
	}
	status.Status = order.OrderSuccess
	return
}

// getDeploymentRequestResources 获取Deployment要请求的资源数
func getDeploymentRequestResources(deploymentRequest *v1.Deployment) (*ResourceInfo, error) {
	var deploymentRequestMemoryBytes uint64 = 0
	var deploymentRequestCpuMill uint64 = 0
	var deploymentRequestGpuNum uint64 = 0
	for _, container := range deploymentRequest.Spec.Template.Spec.Containers {
		sizeByte, err := getRequestsMemoryBytes(&container)
		if err != nil {
			return nil, err
		}
		deploymentRequestMemoryBytes += sizeByte
		cpuMill, err := getRequestsCpuMill(&container)
		if err != nil {
			return nil, err
		}
		deploymentRequestCpuMill += cpuMill
		gpuNum, err := getRequestsGpuNum(&container)
		if err != nil {
			return nil, err
		}
		deploymentRequestGpuNum += gpuNum
	}
	return &ResourceInfo{
		CpuMill:     deploymentRequestCpuMill,
		MemoryBytes: deploymentRequestMemoryBytes,
		GpuNum:      deploymentRequestGpuNum,
	}, nil
}
