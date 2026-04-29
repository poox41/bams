package dispatch

import (
	"dap-scheduler/internal/model/task"
	"dap-scheduler/internal/storage"
)

func FindByDisPatchId(dispatchId uint) *task.K8sDispatch {
	k8sDispatch := task.K8sDispatch{}
	storage.Db.Where("dispatch_id = ?", dispatchId).First(&k8sDispatch)
	return &k8sDispatch
}
