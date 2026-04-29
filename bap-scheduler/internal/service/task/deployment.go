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

	"k8s.io/apimachinery/pkg/api/errors"
	v1 "k8s.io/apimachinery/pkg/apis/meta/v1"
)

var deploymentService = &DeploymentService{}

func GetDeploymentService() *DeploymentService {
	return deploymentService
}

type DeploymentService struct {
}

func (deployment *DeploymentService) Status(taskId string) (*task2.DeploymentStatusInfo, error) {
	deploymentDao := task.GetDeploymentTaskDao()
	deploymentInfo, err := deploymentDao.FindByTaskId(taskId)
	if err != nil {
		return nil, errs.NewBizErr(404, "deployment task not found")
	}
	OrderInfo, err := order.GetTaskOrderDao().FindOrder(taskId)
	if err != nil {
		return nil, errs.NewBizErr(404, "Order not found")
	}
	status, _ := GetK8sServiceService().K8sServiceStatus(taskId)
	return &task2.DeploymentStatusInfo{
		TaskId:        taskId,
		OrderStatus:   OrderInfo.OrderStatus,
		TaskStatus:    deploymentInfo.Status,
		StatusInfo:    string_util.CoverNilString(deploymentInfo.StatusInfo),
		ServiceStatus: status,
	}, nil
}

func (deployment *DeploymentService) DeleteK8sDeployment(namespace string, appName string) error {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	propagationPolicy := v1.DeletePropagationForeground
	err = client.AppsV1().Deployments(namespace).Delete(context.TODO(), appName, v1.DeleteOptions{PropagationPolicy: &propagationPolicy})
	if err == nil || errors.IsNotFound(err) {
		return nil
	}
	return err
}

// 此方法会删除在K8S中的资源，包括Service
func (deployment *DeploymentService) deleteDeployment(taskId string, namespace string) (retErr error) {
	taskInfo, err := task.GetTaskDao().FindByTaskId(taskId)
	if err != nil {
		return err
	}
	if taskInfo == nil {
		global.Logger.Error("delete deployment task failed. taskid " + taskId + " " + err.Error())
		// 这种情况我们不再报错
		return nil
	}
	deploymentTask, err := task.GetDeploymentTaskDao().FindByTaskId(taskId)
	if err != nil {
		return err
	}
	// status := task2.DeploymentStatus(deploymentTask.Status)
	// if status != task2.DeploymentStop && status != task2.DeploymentFailed && status != task2.DeploymentCancel && status != task2.DeploymentPending {
	// 	return errs.NewBizErr(500, "deployment task is not stop/failed/cancel/pending,can not delete this task")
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
	if err := deployment.DeleteK8sDeployment(namespace, deploymentTask.AppName); err != nil {
		global.Logger.Error("delete k8s deployment resource failed." + err.Error())
		return err
	}
	return task.GetDeploymentTaskDao().UpdateStatus(taskId, task2.DeploymentDeleted, []task2.DeploymentStatus{}, "deployment deleted")
}

func (deployment *DeploymentService) StopDeployment(taskId string, namespace string) error {
	deploymentTask, err := task.GetDeploymentTaskDao().FindByTaskId(taskId)
	if err != nil {
		return err
	}
	status := task2.DeploymentStatus(deploymentTask.Status)
	if status != task2.DeploymentCreating && status != task2.DeploymentRunning && status != task2.DeploymentPending {
		return errs.NewBizErr(500, "deployment task is not creating/running/pending,can not stop this task")
	}
	if err := deployment.StopK8sDeployment(deploymentTask.AppName, namespace); err != nil {
		return err
	}
	return task.GetDeploymentTaskDao().UpdateStatus(taskId, task2.DeploymentStop,
		[]task2.DeploymentStatus{task2.DeploymentCreating, task2.DeploymentRunning, task2.DeploymentPending}, "deployment stop")
}

func (deployment *DeploymentService) StopK8sDeployment(appName string, namespace string) error {
	client, err := k8sclient.Client.GetClient()
	if err != nil {
		return err
	}
	// 将deployment的Replicas设置为0
	deploymentInterface := client.AppsV1().Deployments(namespace)
	deploymentK8s, err := deploymentInterface.Get(context.TODO(), appName, v1.GetOptions{})
	if err != nil {
		return err
	}
	deploymentK8s.Spec.Replicas = util.CoverInt32Pointer(0)
	if _, err := deploymentInterface.Update(context.TODO(), deploymentK8s, v1.UpdateOptions{}); err != nil {
		return err
	}
	return nil
}

func (deployment *DeploymentService) restartDeployment(taskId string, namespace string) error {
	deploymentTask, err := task.GetDeploymentTaskDao().FindByTaskId(taskId)
	if err != nil {
		return err
	}
	status := task2.DeploymentStatus(deploymentTask.Status)
	if status != task2.DeploymentStop {
		return errs.NewBizErr(500, "deployment task is not stop,can not delete this task")
	}
	// 如果存在已经处理好的restart记录,先删掉
	orderObj, _ := order.GetTaskOrderDaoWithDb().FindOrderByType(taskId, task2.RESTART)
	if orderObj != nil {
		if orderObj.OrderStatus != order.OrderFinished {
			return errs.NewBizErr(500, "deployment task already has restar order")
		} else {
			order.GetTaskOrderDaoWithDb().DeleteOrderById(orderObj.ID)
		}
	}

	// 重启状态变更排队中
	if err := task.GetDeploymentTaskDao().UpdateStatus(taskId, task2.DeploymentWaiting, []task2.DeploymentStatus{task2.DeploymentStop}, "restart deployment"); err != nil {
		return err
	}
	// 增加一条重启order
	if err := order.GetTaskOrderDaoWithDb().AddTask(taskId, task2.Deployment, task2.RESTART, ""); err != nil {
		return err
	}
	return nil
}

func (deployment *DeploymentService) deleteDeploymentByNs(ns string) error {
	deploys, err := task.GetDeploymentTaskDao().GetNsTaskByStatus(ns, []task2.DeploymentStatus{
		task2.DeploymentRunning, task2.DeploymentCreating, task2.DeploymentPending, task2.DeploymentWaiting, task2.DeploymentStop})
	if err != nil {
		return err
	}
	for _, j := range *deploys {
		err := deployment.deleteDeployment(j.TaskId, j.Namespace)
		if err != nil {
			global.Logger.Error("delete deployment failed task_id " + j.TaskId + " " + err.Error())
		}
	}
	return nil
}
