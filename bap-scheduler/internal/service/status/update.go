package status

import (
	taskDao "dap-scheduler/internal/dao/task"
	"dap-scheduler/internal/global"
	"dap-scheduler/internal/global/pool"
	"dap-scheduler/internal/model/task"
	"dap-scheduler/internal/pkg/util"
	"runtime/debug"
	"sync"
)

type UpdateHandler struct {
	updateLock sync.Mutex
}

func (handler *UpdateHandler) HandleUpdateStatus() {
	if !handler.updateLock.TryLock() {
		global.Logger.Info("another order processor is running, skip UpdateStatus")
		return
	}
	defer func() {
		handler.updateLock.Unlock()
		if r := recover(); r != nil {
			stack := string(debug.Stack())
			if errStr, ok := r.(string); ok {
				global.Logger.Error("task status update handler catch a panic:" + errStr + "\n" + stack)
			} else if err, ok := r.(error); ok {
				global.Logger.Error("task status update handler catch a panic:" + util.ErrorUnwrap(err) + "\n" + stack)
			}
		}
	}()
	handler.start()
}

func (handler *UpdateHandler) start() {
	handler.startJob()
	handler.startDeployment()
}

func (handler *UpdateHandler) startJob() {
	jobDao := taskDao.GetJobTaskDao()
	statuses := []task.JobStatus{task.JobCreating, task.JobRunning}
	for true {
		jobs, err := jobDao.FindUnUpdateJob(5, statuses, 10)
		if err != nil {
			global.Logger.Error("get job failed, finished loop " + err.Error())
			break
		}
		if len(jobs) < 1 {
			break
		}
		handler.asyncUpdateJobsStatus(&jobs)
	}
}

func (handler *UpdateHandler) asyncUpdateJobsStatus(jobs *[]task.JobTask) {
	statusPool := pool.GetStatusPool()
	// 放到pool中异步执行,当pool中满时，应该阻塞当前协程
	for _, job := range *jobs {
		statusPool.AddNewFun(func(param any) {
			jobP := util.TypeTrans[task.JobTask](param)
			updateJob(jobP)
		}, job)
	}
}

func (handler *UpdateHandler) startDeployment() {
	deploymentDao := taskDao.GetDeploymentTaskDao()
	// 这些状态的Deployment需要检查状态
	statuses := []task.DeploymentStatus{task.DeploymentCreating, task.DeploymentRunning, task.DeploymentPending}
	for true {
		deployments, err := deploymentDao.FindUnUpdateDeployment(5, statuses, 10)
		if err != nil {
			global.Logger.Error("get deployment failed, finished loop")
			break
		}
		if len(deployments) < 1 {
			break
		}
		handler.asyncUpdateDeploymentsStatus(&deployments)
	}
}

func (handler *UpdateHandler) asyncUpdateDeploymentsStatus(deployments *[]task.DeploymentTask) {
	statusPool := pool.GetStatusPool()
	// 放到pool中异步执行,当pool中满时，应该阻塞当前协程
	for _, deployment := range *deployments {
		statusPool.AddNewFun(func(param any) {
			deploymentP := util.TypeTrans[task.DeploymentTask](param)
			updateDeployment(deploymentP)
		}, deployment)
	}
}
