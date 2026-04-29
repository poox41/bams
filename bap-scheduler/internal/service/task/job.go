package task

import (
	"context"
	"dap-scheduler/internal/dao/order"
	"dap-scheduler/internal/dao/task"
	"dap-scheduler/internal/global"
	"dap-scheduler/internal/global/errs"
	task2 "dap-scheduler/internal/model/task"
	"dap-scheduler/internal/pkg/k8sresource"
	"dap-scheduler/internal/pkg/util"
	"dap-scheduler/internal/pkg/util/string_util"
	"dap-scheduler/pkg/k8sclient"
	"errors"

	k8serr "k8s.io/apimachinery/pkg/api/errors"

	v1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

var jobService = &JobService{}

func GetJobService() *JobService {
	return jobService
}

type JobService struct {
}

func (job *JobService) Status(taskId string) (*task2.JobStatusInfo, error) {
	jobDao := task.GetJobTaskDao()
	jobInfo, err := jobDao.FindByTaskId(taskId)
	if err != nil {
		return nil, errs.NewBizErr(404, "job task not found")
	}
	OrderInfo, err := order.GetTaskOrderDao().FindOrder(taskId)
	if err != nil {
		return nil, errs.NewBizErr(404, "Order not found")
	}
	status, _ := GetK8sServiceService().K8sServiceStatus(taskId)
	return &task2.JobStatusInfo{
		TaskId:        taskId,
		OrderStatus:   OrderInfo.OrderStatus,
		TaskStatus:    jobInfo.Status,
		StatusInfo:    string_util.CoverNilString(jobInfo.StatusInfo),
		ServiceStatus: status,
	}, nil
}

func (job *JobService) DeleteK8sJob(namespace string, taskId string) error {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	propagationPolicy := v1.DeletePropagationForeground
	err = client.BatchV1().Jobs(namespace).Delete(context.TODO(), taskId, v1.DeleteOptions{
		PropagationPolicy: &propagationPolicy,
	})
	if err == nil || k8serr.IsNotFound(err) {
		return nil
	}
	return err
}

func (job *JobService) deleteJob(taskId string, namespace string) (retErr error) {
	taskInfo, err := task.GetTaskDao().FindByTaskId(taskId)
	if err != nil {
		return err
	}
	if taskInfo == nil {
		global.Logger.Error("delete job task failed. taskid " + taskId + " " + err.Error())
		// 这种情况我们不再报错
		return nil
	}
	// jobTask, err := task.GetJobTaskDao().FindByTaskId(taskId)
	// if err != nil {
	// 	return err
	// }
	// status := task2.JobStatus(jobTask.Status)
	// if status != task2.JobStop && status != task2.JobFailed && status != task2.JobSuccess && status != task2.JobCancel {
	// 	return errs.NewBizErr(500, "job task is not stop/failed,can not delete this task")
	// }
	if taskInfo.EnableSecret {
		if err := k8sresource.DeleteK8sSecret(taskInfo.Namespace, *taskInfo.SecretName); err != nil {
			return err
		}
	}
	if taskInfo.EnableService {
		if err := k8sresource.DeleteK8sService(taskInfo.Namespace, *taskInfo.ServiceName); err != nil {
			return err
		}
	}
	if err := job.DeleteK8sJob(namespace, taskId); err != nil {
		global.Logger.Error("delete k8s job resource failed." + err.Error())
		return err
	}
	return task.GetJobTaskDao().UpdateStatus(taskId, task2.JobDeleted, []task2.JobStatus{}, "job deleted")
}

func (job *JobService) StopJob(taskId string, namespace string) error {
	jobTask, err := task.GetJobTaskDao().FindByTaskId(taskId)
	if err != nil {
		return err
	}
	status := task2.JobStatus(jobTask.Status)
	if status != task2.JobCreating && status != task2.JobRunning {
		return errs.NewBizErr(500, "job task is not creating/running,can not stop this task")
	}
	if err := job.StopK8sJob(taskId, namespace); err != nil {
		return err
	}
	return task.GetJobTaskDao().UpdateStatus(taskId, task2.JobStop, []task2.JobStatus{task2.JobCreating, task2.JobRunning}, "job stop")
}

// StopK8sJob 停止K8S中的Job
func (job *JobService) StopK8sJob(taskId string, namespace string) error {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	// 更新Job的ActiveDeadlineSeconds为1秒
	k8sJob, err := client.BatchV1().Jobs(namespace).Get(context.TODO(), taskId, v1.GetOptions{})
	if err != nil {
		return err
	}
	k8sJob.Spec.ActiveDeadlineSeconds = util.ToPointer(int64(1))
	if _, err := client.BatchV1().Jobs(namespace).Update(context.TODO(), k8sJob, v1.UpdateOptions{}); err != nil {
		return err
	}
	return nil
}

func (job *JobService) restartJob(taskId string, namespace string) error {
	return errors.New("job not support restart")
}

func (job *JobService) deleteJobByNs(ns string) error {
	jobs, err := task.GetJobTaskDao().GetNsTaskByStatus(ns, []task2.JobStatus{
		task2.JobWaiting, task2.JobCreating, task2.JobRunning, task2.JobStop})
	if err != nil {
		return err
	}
	for _, j := range *jobs {
		err := job.deleteJob(j.TaskId, j.Namespace)
		if err != nil {
			global.Logger.Error("delete job failed task_id " + j.TaskId + " " + err.Error())
		}
	}
	return nil
}
