package router

import (
	"dap-scheduler/internal/api/task"
)

func setApiRouter(r *resource) {
	taskHandler := task.New(r.logger, r.db.GetDbW())

	taskGroup := r.mux.Group("/task")
	{
		//Job
		taskGroup.POST("/job/create", taskHandler.CreateJob)
		taskGroup.GET("/job/:taskId/status", taskHandler.JobStatus)
		//Deployment
		taskGroup.POST("/deployment/create", taskHandler.CreateDeployment)
		taskGroup.GET("/deployment/:taskId/status", taskHandler.DeploymentStatus)
		//
		taskGroup.POST("/:taskId/cancel", taskHandler.CancelTask)
		taskGroup.POST("/:taskId/stop", taskHandler.StopTask)
		taskGroup.POST("/:taskId/restart", taskHandler.RestartTask)
		taskGroup.POST("/:taskId/delete", taskHandler.DeleteTask)
		taskGroup.POST("/namespace/:namespace/delete", taskHandler.DeleteNsTask)
	}
}
