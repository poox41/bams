package status

import (
	"context"
	"dap-scheduler/internal/common"
	"dap-scheduler/internal/dao/task"
	"dap-scheduler/internal/global"
	task2 "dap-scheduler/internal/model/task"
	"dap-scheduler/internal/pkg/util"
	task3 "dap-scheduler/internal/service/task"
	"dap-scheduler/pkg/k8sclient"
	"strconv"
	"time"

	v1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

func updateDeployment(deploymentTask *task2.DeploymentTask) {
	taskLock, err := common.GetBizLock(&deploymentTask.TaskId)
	if err != nil {
		global.Logger.Error("update deployment get lock failed,taskId:" + deploymentTask.TaskId + " .")
		return
	}
	if !taskLock.TryLock() {
		global.Logger.Warn("update deployment (taskId:" + deploymentTask.TaskId + ") is lock,skip this deployment task.")
		return
	}
	defer func() {
		err := taskLock.UnLock()
		if err != nil {
			global.Logger.Error("update deployment (taskId:" + deploymentTask.TaskId + ") unlock failed. " + err.Error())
		}
		if r := recover(); r != nil {
			global.Logger.Error("update deployment task status failed,taskId:" + deploymentTask.TaskId + "." + util.RecoverInfo(r))
			err := task.GetDeploymentTaskDao().UpdateUpdateTime(deploymentTask.TaskId)
			if err != nil {
				global.Logger.Error("update deployment task failed. task_id:" + deploymentTask.TaskId)
			}
		}
	}()
	err = handleDeployment(deploymentTask)
	if err != nil {
		panic(err)
	}
}

func handleDeployment(deploymentTask *task2.DeploymentTask) error {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	deploymentPods, err := client.CoreV1().Pods(deploymentTask.Namespace).List(context.TODO(), v1.ListOptions{
		LabelSelector: "app=" + deploymentTask.AppName,
	})
	if err != nil {
		return err
	}
	var newStatus task2.DeploymentStatus
	var statusInfo string
	if len(deploymentPods.Items) < 1 {
		newStatus = task2.DeploymentFailed
		statusInfo = "deployment pods num is " + strconv.Itoa(len(deploymentPods.Items))
	} else {
		statuses := coverStatus(deploymentPods)
		if statuses.isAllSucceeded() {
			newStatus = task2.DeploymentStop
			statusInfo = "deployment finished"
		} else if statuses.isAllRunning() {
			// 如果重启过，则判定运行异常
			var haveRestart bool
			for _, pod := range deploymentPods.Items {
				for _, status := range pod.Status.ContainerStatuses {
					if status.RestartCount > 0 {
						haveRestart = true
					}
				}
			}
			if haveRestart {
				newStatus = task2.DeploymentPending
				statusInfo = "running failed plz check log"
			} else {
				newStatus = task2.DeploymentRunning
				statusInfo = "deployment is running"
			}
		} else if statuses.haveFailed() {
			newStatus = task2.DeploymentFailed
			var reason string
			for _, pod := range deploymentPods.Items {
				for _, containerStatus := range pod.Status.ContainerStatuses {
					if ter := containerStatus.State.Terminated; ter != nil {
						reason = ter.Reason
					}
				}
				reason += ". "
			}
			statusInfo = "deployment failed. detail: " + reason
		} else if statuses.havePending() {
			// 检查Creating超时，就Stop
			if deploymentTask.StatusCreatingTime != nil && time.Now().Sub(*deploymentTask.StatusCreatingTime) > 120*time.Second {
				allPodPulling, err := isAllPodPulling(deploymentPods)
				if err != nil {
					return err
				}
				if *allPodPulling {
					newStatus = task2.DeploymentCreating
					statusInfo = "deployment is pulling image"
				} else {
					global.Logger.Error("taskId:" + deploymentTask.TaskId + " creating time out.stop it")
					newStatus = task2.DeploymentFailed
					statusInfo = "deployment creating time out"
					// time out的时候进行stop操作，防止继续运行
					if err := task3.GetDeploymentService().StopK8sDeployment(deploymentTask.TaskId, deploymentTask.Namespace); err != nil {
						global.Logger.Error("stop k8s deployment failed." + err.Error())
					}
				}
			} else {
				newStatus = task2.DeploymentCreating
				statusInfo = "deployment is creating"
			}
		} else {
			newStatus = task2.DeploymentStatus(deploymentTask.Status)
			global.Logger.Error("unknown status")
			statusInfo = "deployment status unknown"
		}
	}
	if string(newStatus) != deploymentTask.Status {
		global.Logger.Info("taskId:" + deploymentTask.TaskId + " " + deploymentTask.Status + " -> " + string(newStatus) + " msg: " + statusInfo)
		//状态变更回调
		if err := task3.GetCallBackService().StatusCall(deploymentTask.TaskId, deploymentTask.Status, string(newStatus)); err != nil {
			global.Logger.Warn("taskId:" + deploymentTask.TaskId + " callback failed." + err.Error())
		}
		return task.GetDeploymentTaskDao().UpdateStatus(deploymentTask.TaskId, newStatus, []task2.DeploymentStatus{task2.DeploymentStatus(deploymentTask.Status)}, statusInfo)
	}

	return nil
}
