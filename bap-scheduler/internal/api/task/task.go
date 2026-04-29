package task

import (
	"dap-scheduler/internal/api"
	"dap-scheduler/internal/code"
	"dap-scheduler/internal/model/task"
	"dap-scheduler/internal/pkg/core"
	"net/http"

	"dap-scheduler/internal/service/dispatch"
	taskService "dap-scheduler/internal/service/task"

	"go.uber.org/zap"
	"gorm.io/gorm"
)

type DispatchParam struct {
	Namespace    string `uri:"namespace" binding:"required"`
	DispatchType string `uri:"type" binding:"required"`
}

type Handler interface {
	CreateJob(c core.Context)
	CreateDeployment(c core.Context)
	CancelTask(c core.Context)
	StopTask(c core.Context)
	RestartTask(c core.Context)
	DeleteTask(c core.Context)
	DeleteNsTask(c core.Context)
	JobStatus(c core.Context)
	DeploymentStatus(c core.Context)
	CallBackExample(c core.Context)
}

type handler struct {
	logger *zap.Logger
	db     *gorm.DB
}

func New(logger *zap.Logger, db *gorm.DB) Handler {
	return &handler{
		logger: logger,
		db:     db,
	}
}

// CreateJob function
// @Summary 创建JOB类型的任务
// @Tag task
// @Accept  json
// @Produce  json
// @Param data body task.CreateJobTask true "issue params"
// @Router /task/job/create [post]
func (h *handler) CreateJob(c core.Context) {
	request := task.CreateJobTask{}
	if err := c.ShouldBindJSON(&request); err != nil {
		c.AbortWithError(core.Error(
			http.StatusBadRequest,
			code.TaskOperatorError,
			err.Error()),
		)
	}
	err := dispatch.GetJobService().Create(&request)
	if err != nil {
		c.AbortWithError(core.Error(
			http.StatusBadRequest,
			code.TaskOperatorError,
			err.Error()),
		)
	}
	c.Payload(api.SuccessBody)
}

// CreateDeployment function
// @Summary 创建Deployment类型的任务
// @Tag task
// @Accept  json
// @Produce  json
// @Param data body task.CreateDeploymentTask true "issue params"
// @Router /task/deployment/create [post]
func (h *handler) CreateDeployment(c core.Context) {
	request := task.CreateDeploymentTask{}
	if err := c.ShouldBindJSON(&request); err != nil {
		c.AbortWithError(core.Error(
			http.StatusBadRequest,
			code.TaskOperatorError,
			err.Error()),
		)
		return
	}
	err := dispatch.GetDeploymentService().Create(&request)
	if err != nil {
		c.AbortWithError(core.Error(
			http.StatusBadRequest,
			code.TaskOperatorError,
			err.Error()),
		)
		return
	}
	c.Payload(api.SuccessBody)
}

// CancelTask function
// @Summary 取消排队中的Task
// @Tag task
// @Produce  json
// @Router /task/{taskId}/cancel [post]
func (h *handler) CancelTask(c core.Context) {
	taskId := c.Param("taskId")
	err := taskService.GetTaskService().Cancel(taskId)
	if err != nil {
		c.AbortWithError(core.Error(
			http.StatusBadRequest,
			code.TaskOperatorError,
			err.Error()),
		)
		return
	}
	c.Payload(api.SuccessBody)
}

// StopTask function
// @Summary 停止运行状态的Task
// @Tag task
// @Produce  json
// @Router /task/{taskId}/stop [post]
func (h *handler) StopTask(c core.Context) {
	taskId := c.Param("taskId")
	if err := taskService.GetTaskService().Stop(taskId); err != nil {
		c.AbortWithError(core.Error(
			http.StatusBadRequest,
			code.TaskOperatorError,
			err.Error()),
		)
		return
	}
	c.Payload(api.SuccessBody)
}

// RestartTask function
// @Summary 重启 停止 状态的Task
// @Tag task
// @Produce  json
// @Router /task/{taskId}/restart [post]
func (h *handler) RestartTask(c core.Context) {
	taskId := c.Param("taskId")
	if err := taskService.GetTaskService().Restart(taskId); err != nil {
		c.AbortWithError(core.Error(
			http.StatusBadRequest,
			code.TaskOperatorError,
			err.Error()),
		)
		return
	}
	c.Payload(api.SuccessBody)
}

// DeleteTask function
// @Summary 删除在K8S中的资源
// @Tag task
// @Produce  json
// @Router /task/{taskId}/delete [post]
func (h *handler) DeleteTask(c core.Context) {
	taskId := c.Param("taskId")
	if err := taskService.GetTaskService().Delete(taskId); err != nil {
		c.AbortWithError(core.Error(
			http.StatusBadRequest,
			code.TaskOperatorError,
			err.Error()),
		)
		return
	}
	c.Payload(api.SuccessBody)
}

// DeleteNsTask function
// @Summary 删除在制定namespace下的任务
// @Tag task
// @Produce  json
// @Router /task/namespace/{namespace}/delete [post]
func (h *handler) DeleteNsTask(c core.Context) {
	ns := c.Param("namespace")
	if err := taskService.GetTaskService().DeleteNsTask(ns); err != nil {
		c.AbortWithError(core.Error(
			http.StatusBadRequest,
			code.TaskOperatorError,
			err.Error()),
		)
		return
	}
	c.Payload(api.SuccessBody)
}

// JobStatus function
// @Summary Job类型状态
// @Tag task
// @Produce  json
// @Router /task/job/{taskId}/status [get]
// @Success 200  object task.JobStatusInfo "成功后返回"
func (h *handler) JobStatus(c core.Context) {
	taskId := c.Param("taskId")
	status, err := taskService.GetJobService().Status(taskId)
	if err != nil {
		c.AbortWithError(core.Error(
			http.StatusBadRequest,
			code.TaskOperatorError,
			err.Error()),
		)
		return
	}
	c.Payload(&status)
}

// DeploymentStatus function
// @Summary Deployment类型状态
// @Tag task
// @Produce  json
// @Router /task/deployment/{taskId}/status [get]
// @Success 200  object task.DeploymentStatusInfo "成功后返回"
func (h *handler) DeploymentStatus(c core.Context) {
	_ = c.Param("taskId")
	taskId := c.Param("taskId")
	status, err := taskService.GetDeploymentService().Status(taskId)
	if err != nil {
		c.AbortWithError(core.Error(
			http.StatusBadRequest,
			code.TaskOperatorError,
			err.Error()),
		)
		return
	}
	c.Payload(&status)
}

// CallBackExample function
// @Summary 回调服务样例
// @Tag example
// @Produce  json
// @Router /example [post]
// @Param data body task.CallBackModel true "issue params"
// @Success 200  "成功后返回"
func (h *handler) CallBackExample(c core.Context) {
	_ = c.Param("taskId")
	taskId := c.Param("taskId")
	status, err := taskService.GetDeploymentService().Status(taskId)
	if err != nil {
		c.AbortWithError(core.Error(
			http.StatusBadRequest,
			code.TaskOperatorError,
			err.Error()),
		)
		return
	}
	c.Payload(&status)
}
