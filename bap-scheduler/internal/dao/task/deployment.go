package task

import (
	"dap-scheduler/internal/model/task"
	"dap-scheduler/internal/storage"
	"encoding/json"
	"errors"
	"time"

	"gorm.io/gorm"
	v1 "k8s.io/api/apps/v1"
)

func GetDeploymentTaskDao() *DeploymentTaskDao {
	return &DeploymentTaskDao{
		db: storage.Db,
	}
}

func GetDeploymentTaskDaoWithDb(db *gorm.DB) *DeploymentTaskDao {
	return &DeploymentTaskDao{
		db: db,
	}
}

type DeploymentTaskDao struct {
	db *gorm.DB
}

func (dao DeploymentTaskDao) AddDeployment(taskId string, appName string, deploymentRequest *v1.Deployment, namespace string) error {
	jsonData, err := json.Marshal(deploymentRequest)
	if err != nil {
		return err
	}
	taskDb := task.DeploymentTask{
		TaskId:     taskId,
		AppName:    appName,
		Namespace:  namespace,
		JsonData:   string(jsonData),
		Status:     string(task.DeploymentWaiting),
		CreateTime: time.Now(),
	}
	if err := dao.db.Save(&taskDb).Error; err != nil {
		return err
	}
	return nil
}

// 根据旧状态修改新状态
func (dao DeploymentTaskDao) UpdateStatus(taskId string, deploymentStatus task.DeploymentStatus, oldStatus []task.DeploymentStatus, k8sStatusInfo string) error {
	var result *gorm.DB
	updateMap := map[string]any{"status": string(deploymentStatus), "create_time": time.Now(), "status_info": k8sStatusInfo}
	// 当状态变更为Creating时，加上status_creating_time时间
	if deploymentStatus == task.DeploymentCreating {
		updateMap["status_creating_time"] = time.Now()
	}

	// 传入空状态代表强制修改状态
	if len(oldStatus) == 0 {
		result = dao.db.Model(&task.DeploymentTask{}).Where("task_id = ?", taskId).Updates(updateMap)
	} else {
		result = dao.db.Model(&task.DeploymentTask{}).Where("task_id = ? and status in ?", taskId, oldStatus).Updates(updateMap)
	}
	if result.Error != nil {
		return result.Error
	}
	if result.RowsAffected < 1 {
		return errors.New("update order failed,taskId not found")
	}
	return nil
}

func (dao DeploymentTaskDao) FindByTaskId(taskId string) (*task.DeploymentTask, error) {
	var deploymentTasks []task.DeploymentTask
	result := dao.db.Where("task_id = ?", taskId).Find(&deploymentTasks)
	if result.Error != nil {
		return nil, result.Error
	}
	if result.RowsAffected < 1 {
		return nil, errors.New("update order failed,taskId not found")
	}
	return &deploymentTasks[0], nil
}

// FindUnUpdateDeployment 找出指定时间内未更新状态的Deployment
func (dao DeploymentTaskDao) FindUnUpdateDeployment(second int, status []task.DeploymentStatus, maxSize int) ([]task.DeploymentTask, error) {
	var deploymentTasks []task.DeploymentTask
	selectUpdateTime := time.Now().Add(time.Duration(-1*second) * time.Second)
	result := dao.db.Model(&task.DeploymentTask{}).Where("(update_time is null or update_time < ?) AND status IN ?", selectUpdateTime, status).
		Order("create_time").Limit(maxSize).Find(&deploymentTasks)
	if result.Error != nil {
		return nil, result.Error
	}
	if result.RowsAffected < 1 {
		return deploymentTasks, nil
	}
	ids := make([]uint, len(deploymentTasks))
	for i, deploymentTask := range deploymentTasks {
		ids[i] = deploymentTask.ID
	}
	if err := dao.db.Model(&task.DeploymentTask{}).Where("id IN ?", ids).Update("update_time", time.Now()).Error; err != nil {
		return deploymentTasks, err
	}
	return deploymentTasks, nil
}

func (dao DeploymentTaskDao) UpdateUpdateTime(taskId string) error {
	result := dao.db.Model(&task.DeploymentTask{}).Where("task_id = ?", taskId).Update("update_time", time.Now())
	if result.Error != nil {
		return result.Error
	}
	return nil
}

func (dao DeploymentTaskDao) GetNsTaskByStatus(ns string, status []task.DeploymentStatus) (*[]task.DeploymentTask, error) {
	deploys := []task.DeploymentTask{}
	result := dao.db.Model(&task.DeploymentTask{}).Where("status IN ? AND namespace = ?", status, ns).Find(&deploys)
	if result.Error != nil {
		return &deploys, result.Error
	}
	return &deploys, nil
}
