package task

import (
	"dap-scheduler/internal/dao/order"
	taskDao "dap-scheduler/internal/dao/task"
	"dap-scheduler/internal/global/errs"
	"dap-scheduler/internal/model/task"
	"errors"
)

var taskService = &TaskService{}

func GetTaskService() *TaskService {
	return taskService
}

type TaskService struct {
}

// Cancel 取消Task
func (service *TaskService) Cancel(taskId string) error {
	OrderDao := order.GetTaskOrderDao()
	Order, err := OrderDao.FindOrder(taskId)
	if err != nil {
		return err
	}

	// ready状态需要取消order
	if Order.OrderStatus == order.OrderReady {
		err = OrderDao.CancelOrder(taskId)
		if err != nil {
			return err
		}
	} else if Order.OrderStatus == order.OrderLock {
		return errs.NewBizErr(500, "Order status is not 'Lock', can not cancel this task")
	} else if Order.OrderStatus == order.OrderProcessing {
		return errs.NewBizErr(500, "Order status is not 'Processing', can not cancel this task")
	}

	switch Order.TaskType {
	case task.Job:
		return service.cancelJob(taskId)
	case task.Deployment:
		return service.cancelDeployment(taskId)
	default:
		return errors.New("unknown task type:" + Order.TaskType)
	}
}

func (service TaskService) cancelJob(taskId string) error {
	jobDao := taskDao.GetJobTaskDao()
	j, err := jobDao.FindByTaskId(taskId)
	if err != nil {
		return err
	}
	if j.Status != string(task.JobWaiting) {
		return errs.NewBizErr(500, "job status is not 'Waitting'")
	}
	return jobDao.UpdateStatus(taskId, task.JobCancel, []task.JobStatus{task.JobWaiting}, "job cancel")
}

func (service TaskService) cancelDeployment(taskId string) error {
	jobDao := taskDao.GetDeploymentTaskDao()
	j, err := jobDao.FindByTaskId(taskId)
	if err != nil {
		return err
	}
	if j.Status != string(task.DeploymentWaiting) {
		return errs.NewBizErr(500, "deployment status is not 'Waitting'")
	}
	return jobDao.UpdateStatus(taskId, task.DeploymentCancel, []task.DeploymentStatus{task.DeploymentWaiting}, "deployment cancel")
}

// Stop 停止在运行状态的Task
func (service *TaskService) Stop(taskId string) error {
	taskEntity, err := taskDao.GetTaskDao().FindByTaskId(taskId)
	if err != nil {
		return err
	}
	if taskEntity == nil {
		return errs.NewBizErr(404, "task not found")
	}
	switch taskEntity.TaskType {
	case task.Job:
		return GetJobService().StopJob(taskId, taskEntity.Namespace)
	case task.Deployment:
		return GetDeploymentService().StopDeployment(taskId, taskEntity.Namespace)
	default:
		return errors.New("unknown task type:" + taskEntity.TaskType)
	}
}

// Restart 重启在运行状态的Task
func (service *TaskService) Restart(taskId string) error {
	taskEntity, err := taskDao.GetTaskDao().FindByTaskId(taskId)
	if err != nil {
		return err
	}
	if taskEntity == nil {
		return errs.NewBizErr(404, "task not found")
	}
	switch taskEntity.TaskType {
	case task.Job:
		return GetJobService().restartJob(taskId, taskEntity.Namespace)
	case task.Deployment:
		return GetDeploymentService().restartDeployment(taskId, taskEntity.Namespace)
	default:
		return errors.New("unknown task type:" + taskEntity.TaskType)
	}
}

// Delete 删除在K8S中的资源
func (service *TaskService) Delete(taskId string) error {
	taskEntity, err := taskDao.GetTaskDao().FindByTaskId(taskId)
	if err != nil {
		return err
	}
	if taskEntity == nil {
		return errs.NewBizErr(404, "task not found")
	}
	switch taskEntity.TaskType {
	case task.Job:
		return GetJobService().deleteJob(taskId, taskEntity.Namespace)
	case task.Deployment:
		return GetDeploymentService().deleteDeployment(taskId, taskEntity.Namespace)
	default:
		return errors.New("unknown task type:" + taskEntity.TaskType)
	}
}

// Delete 删除在K8S中的namespace下的资源
func (service *TaskService) DeleteNsTask(ns string) error {
	if err := GetJobService().deleteJobByNs(ns); err != nil {
		return err
	}
	if err := GetDeploymentService().deleteDeploymentByNs(ns); err != nil {
		return err
	}
	return nil
}
