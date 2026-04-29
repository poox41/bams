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

	v12 "k8s.io/api/core/v1"
	v1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

func updateJob(jobTask *task2.JobTask) {
	taskLock, err := common.GetBizLock(&jobTask.TaskId)
	if err != nil {
		global.Logger.Error("update job get lock failed,taskId:" + jobTask.TaskId + " .")
		return
	}
	if !taskLock.TryLock() {
		global.Logger.Warn("update job (taskId:" + jobTask.TaskId + ") is lock,skip this job task.")
		return
	}
	defer func() {
		err := taskLock.UnLock()
		if err != nil {
			global.Logger.Error("update job (taskId:" + jobTask.TaskId + ") unlock failed. " + err.Error())
		}
		if r := recover(); r != nil {
			global.Logger.Error("update job task status failed,taskId:" + jobTask.TaskId + "." + util.RecoverInfo(r))
			err := task.GetJobTaskDao().UpdateUpdateTime(jobTask.TaskId)
			if err != nil {
				global.Logger.Error("update job task failed. task_id:" + jobTask.TaskId)
			}
		}
	}()
	err = handleJob(jobTask)
	if err != nil {
		panic(err)
	}
}

func handleJob(jobTask *task2.JobTask) error {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	jobPods, err := client.CoreV1().Pods(jobTask.Namespace).List(context.TODO(), v1.ListOptions{
		LabelSelector: "dap_job_id=" + jobTask.JobId,
	})
	if err != nil {
		return err
	}
	var newStatus task2.JobStatus
	var statusInfo string
	if len(jobPods.Items) < 1 {
		newStatus = task2.JobFailed
		statusInfo = "job pods num is " + strconv.Itoa(len(jobPods.Items))
	} else {
		statuses := coverStatus(jobPods)
		if statuses.isAllSucceeded() {
			newStatus = task2.JobSuccess
			statusInfo = "job success"
		} else if statuses.isAllRunning() {
			newStatus = task2.JobRunning
			statusInfo = "job is running"
		} else if statuses.haveFailed() {
			newStatus = task2.JobFailed
			var reason string
			for _, pod := range jobPods.Items {
				for _, containerStatus := range pod.Status.ContainerStatuses {
					if ter := containerStatus.State.Terminated; ter != nil {
						reason = ter.Reason
					}
				}
				reason += ". "
			}
			statusInfo = "job failed. detail: " + reason
		} else if statuses.havePending() {
			// 检查Creating超时，就Stop
			if jobTask.StatusCreatingTime != nil && time.Now().Sub(*jobTask.StatusCreatingTime) > 120*time.Second {
				allPodPulling, err := isAllPodPulling(jobPods)
				if err != nil {
					return err
				}
				if *allPodPulling {
					newStatus = task2.JobCreating
					statusInfo = "job is pulling image"
				} else {
					global.Logger.Error("taskId:" + jobTask.TaskId + " creating time out.stop it")
					newStatus = task2.JobFailed
					statusInfo = "job creating time out"
					// time out的时候进行stop操作，防止继续运行
					if err := task3.GetJobService().StopK8sJob(jobTask.TaskId, jobTask.Namespace); err != nil {
						global.Logger.Error("stop k8s job failed." + err.Error())
					}
				}
			} else {
				newStatus = task2.JobCreating
				statusInfo = "job is creating"
			}
		} else {
			newStatus = task2.JobStatus(jobTask.Status)
			global.Logger.Error("unknown status")
			statusInfo = "job status unknown"
		}
	}
	if newStatus == task2.JobFailed {
		//if err := task3.GetJobService().StopK8sJob(jobTask.TaskId, jobTask.Namespace); err != nil {
		//	global.Logger.Error("stop k8s job failed." + err.Error())
		//}
	}
	if string(newStatus) != jobTask.Status {
		global.Logger.Info("taskId:" + jobTask.TaskId + " " + jobTask.Status + " -> " + string(newStatus) + " msg: " + statusInfo)
		//状态变更回调
		if err := task3.GetCallBackService().StatusCall(jobTask.TaskId, jobTask.Status, string(newStatus)); err != nil {
			global.Logger.Warn("taskId:" + jobTask.TaskId + " callback failed." + err.Error())
		}
		return task.GetJobTaskDao().UpdateStatus(jobTask.TaskId, newStatus, []task2.JobStatus{task2.JobStatus(jobTask.Status)}, statusInfo)
	}
	return nil
}

func coverStatus(pods *v12.PodList) StatusCollect {
	phases := make([]v12.PodPhase, len(pods.Items))
	for i, pod := range pods.Items {
		phases[i] = pod.Status.Phase
	}
	return StatusCollect{
		phases,
	}
}
