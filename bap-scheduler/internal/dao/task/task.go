package task

import (
	"dap-scheduler/internal/model/task"
	"dap-scheduler/internal/storage"
	"encoding/json"
	"time"

	"gorm.io/gorm"
	v1 "k8s.io/api/core/v1"
)

func GetTaskDao() *TaskDao {
	return &TaskDao{
		db: storage.Db,
	}
}

func GetTaskDaoWithDb() *TaskDao {
	return &TaskDao{
		db: storage.Db,
	}
}

type TaskDao struct {
	db *gorm.DB
}

func (dao TaskDao) AddTask(
	meta task.MetaInfo, taskType string, enableService bool, serviceK8sRequest *v1.Service, serviceName *string, enableSecret bool, secretK8sRequest *v1.Secret, secretName *string,
) error {
	var serviceK8sRequestJson *string
	var secretK8sRequestJson *string
	if serviceK8sRequest != nil {
		bytes, err := json.Marshal(serviceK8sRequest)
		if err != nil {
			panic(err)
		}
		jsonStr := string(bytes)
		serviceK8sRequestJson = &jsonStr
	}
	if secretK8sRequest != nil {
		bytes, err := json.Marshal(secretK8sRequest)
		if err != nil {
			panic(err)
		}
		jsonStr := string(bytes)
		secretK8sRequestJson = &jsonStr
	}
	taskDb := task.Task{
		TaskId:        meta.TaskId,
		TaskType:      taskType,
		Namespace:     meta.Namespace,
		EnableService: enableService,
		ServiceInfo:   serviceK8sRequestJson,
		ServiceName:   serviceName,
		EnableSecret:  enableSecret,
		SecretInfo:    secretK8sRequestJson,
		SecretName:    secretName,
		CallbackUrl:   meta.CallbackUrl,
		CreateTime:    time.Now(),
	}
	if err := dao.db.Save(&taskDb).Error; err != nil {
		return err
	}
	return nil
}

func (dao TaskDao) FindByTaskId(taskId string) (*task.Task, error) {
	var task task.Task
	result := dao.db.Where("task_id = ?", taskId).Find(&task)
	if result.Error != nil {
		return nil, result.Error
	}
	if result.RowsAffected < 1 {
		return nil, nil
	}
	return &task, nil
}
