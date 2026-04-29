package task

import (
	"dap-scheduler/internal/global"
	"dap-scheduler/internal/model/task"
	"dap-scheduler/internal/storage"
	"encoding/json"
	"errors"
	"fmt"
	"time"

	"gorm.io/gorm"
	batchV1 "k8s.io/api/batch/v1"
)

func GetJobTaskDao() *JobTaskDao {
	return &JobTaskDao{
		db: storage.Db,
	}
}

func GetJobTaskDaoWithDb() *JobTaskDao {
	return &JobTaskDao{
		db: storage.Db,
	}
}

type JobTaskDao struct {
	db *gorm.DB
}

func (dao JobTaskDao) AddJob(taskId string, jobId string, jobRequest *batchV1.Job, namespace string) error {
	jsonData, err := json.Marshal(jobRequest)
	if err != nil {
		panic(err)
	}
	taskDb := task.JobTask{
		TaskId:     taskId,
		JobId:      jobId,
		JsonData:   string(jsonData),
		Namespace:  namespace,
		Status:     string(task.JobWaiting),
		CreateTime: time.Now(),
	}
	if err := dao.db.Save(&taskDb).Error; err != nil {
		return err
	}
	return nil
}

func (dao JobTaskDao) UpdateStatus(taskId string, jobStatus task.JobStatus, oldStatus []task.JobStatus, k8sStatusInfo string) error {
	var result *gorm.DB
	updateMap := map[string]any{"status": string(jobStatus), "create_time": time.Now(), "status_info": k8sStatusInfo}
	// 当状态变更为Creating时，加上status_creating_time时间
	if jobStatus == task.JobCreating {
		updateMap["status_creating_time"] = time.Now()
	}

	// 传入空状态代表强制修改状态
	if len(oldStatus) == 0 {
		result = dao.db.Model(&task.JobTask{}).Where("task_id = ?", taskId).Updates(updateMap)
	} else {
		result = dao.db.Model(&task.JobTask{}).Where("task_id = ? and status in ?", taskId, oldStatus).Updates(updateMap)
	}
	if result.Error != nil {
		return result.Error
	}
	if result.RowsAffected < 1 {
		global.Logger.Warn(fmt.Sprintf("update job task status failed from %v to %s", oldStatus, jobStatus))
		return nil
	}
	return nil
}

func (dao JobTaskDao) UpdateStatusInfo(taskId string, k8sStatusInfo string) error {
	updateMap := map[string]any{"status_info": k8sStatusInfo}
	result := dao.db.Model(&task.JobTask{}).Where("task_id = ?", taskId).Updates(updateMap)
	if result.Error != nil {
		return result.Error
	}
	if result.RowsAffected < 1 {
		return errors.New("update task status failed,taskId not found")
	}
	return nil
}

func (dao JobTaskDao) FindByTaskId(taskId string) (*task.JobTask, error) {
	var jobTasks []task.JobTask
	result := dao.db.Where("task_id = ?", taskId).Find(&jobTasks)
	if result.Error != nil {
		return nil, result.Error
	}
	if result.RowsAffected < 1 {
		return nil, errors.New("update order failed,taskId not found")
	}
	return &jobTasks[0], nil
}

// FindUnUpdateJob 找出指定时间内未更新状态的Job
func (dao JobTaskDao) FindUnUpdateJob(second int, status []task.JobStatus, maxSize int) ([]task.JobTask, error) {
	var jobTasks []task.JobTask
	selectUpdateTime := time.Now().Add(time.Duration(-1*second) * time.Second)
	result := dao.db.Model(&task.JobTask{}).Where("(update_time is null or update_time < ?) AND status IN ?", selectUpdateTime, status).
		Order("create_time").Limit(maxSize).Find(&jobTasks)
	if result.Error != nil {
		return nil, result.Error
	}
	if result.RowsAffected < 1 {
		return jobTasks, nil
	}
	ids := make([]uint, len(jobTasks))
	for i, jobTask := range jobTasks {
		ids[i] = jobTask.ID
	}
	if err := dao.db.Model(&task.JobTask{}).Where("id IN ?", ids).Update("update_time", time.Now()).Error; err != nil {
		return jobTasks, err
	}
	return jobTasks, nil
}

func (dao JobTaskDao) UpdateUpdateTime(taskId string) error {
	result := dao.db.Model(&task.JobTask{}).Where("task_id = ?", taskId).Update("update_time", time.Now())
	if result.Error != nil {
		return result.Error
	}
	return nil
}

func (dao JobTaskDao) GetNsTaskByStatus(ns string, status []task.JobStatus) (*[]task.JobTask, error) {
	var jobs []task.JobTask
	result := dao.db.Model(&task.JobTask{}).Where("status IN ? AND namespace = ?", status, ns).Find(&jobs)
	if result.Error != nil {
		return &jobs, result.Error
	}
	return &jobs, nil
}
