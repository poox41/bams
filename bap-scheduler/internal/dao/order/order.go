package order

import (
	"dap-scheduler/internal/global"
	"dap-scheduler/internal/model/task"
	"dap-scheduler/internal/storage"
	"errors"
	"time"

	"github.com/google/uuid"
	"gorm.io/gorm"
)

func GetTaskOrderDao() *TaskOrderDao {
	return &TaskOrderDao{
		db: storage.Db,
	}
}

func GetTaskOrderDaoWithDb() *TaskOrderDao {
	return &TaskOrderDao{
		db: storage.Db,
	}
}

const (
	OrderReady      = "READY"
	OrderCancel     = "CANCEL"
	OrderLock       = "LOCK"
	OrderProcessing = "PROCESSING"
	OrderFinished   = "FINISHED"
)

const (
	LockIdField      = "lock_id"
	OrderStatusField = "order_status"
	FreeTimeField    = "free_time"
	LockTime         = "lock_time"
)

type TaskOrderDao struct {
	db *gorm.DB
}

// AddTask 添加Task
func (dao *TaskOrderDao) AddTask(taskId string, taskType string, orderType string, requestData string) error {
	taskOrder := task.TaskOrder{
		TaskId:      taskId,
		TaskType:    taskType,
		OrderType:   orderType,
		RequestData: requestData,
		OrderStatus: OrderReady,
		LockId:      nil,
		CreateTime:  time.Now(),
	}
	result := dao.db.Save(&taskOrder)
	if result.Error != nil {
		return result.Error
	}
	return nil
}

// ReadyOrder 查询出未完成状态的task
func (dao *TaskOrderDao) ReadyOrder(maxTaskNum int) ([]task.TaskOrder, error) {
	var orders []task.TaskOrder
	lockId := uuid.New().String()
	result := dao.db.Model(&task.TaskOrder{}).
		Where(OrderStatusField+" = ? AND ( free_time < ? OR free_time is null )", OrderReady, time.Now()).
		Order("create_time").
		Limit(maxTaskNum).Updates(map[string]any{LockIdField: lockId, OrderStatusField: OrderLock, LockTime: time.Now()})
	if result.Error != nil {
		return nil, result.Error
	}
	// 直接返回空数组
	if result.RowsAffected < 1 {
		return orders, nil
	}
	if err := dao.db.Where(LockIdField, lockId).Find(&orders).Error; err != nil {
		return nil, err
	}
	return orders, nil
}

// FinishTask 将给定的task设置为完成状态
func (dao *TaskOrderDao) FinishTask(taskId string) error {
	result := dao.db.Model(&task.TaskOrder{}).Where("task_id = ?", taskId).Update(OrderStatusField, OrderFinished)
	if result.Error != nil {
		return result.Error
	}
	return nil
}

// FreeOrder 将Order重新设置为Ready状态，同时设置下次最早能被拿出来的时间
func (dao *TaskOrderDao) FreeOrder(orderId uint, taskId string, freeTime time.Time) error {
	result := dao.db.Model(&task.TaskOrder{}).Where("id = ? and task_id = ?", orderId, taskId).
		Updates(map[string]any{LockIdField: nil, OrderStatusField: OrderReady, FreeTimeField: freeTime, LockTime: nil})
	if result.Error != nil {
		return result.Error
	}
	if result.RowsAffected < 1 {
		return errors.New("update order failed,taskId not found")
	}
	return nil
}

func (dao *TaskOrderDao) ProcessingOrder(orderId uint, taskId string) error {
	result := dao.db.Model(&task.TaskOrder{}).Where("id = ? and task_id = ?", orderId, taskId).Update(OrderStatusField, OrderProcessing)
	if result.Error != nil {
		return result.Error
	}
	if result.RowsAffected < 1 {
		return errors.New("update order failed,taskId not found")
	}
	return nil
}

func (dao *TaskOrderDao) FindOrder(taskId string) (*task.TaskOrder, error) {
	var order task.TaskOrder
	result := dao.db.Where("task_id = ?", taskId).Order("create_time DESC").Limit(1).Find(&order)
	if result.Error != nil {
		return nil, result.Error
	}
	if result.RowsAffected < 1 {
		return nil, errors.New("task id not found")
	}
	return &order, nil
}

func (dao *TaskOrderDao) FindOrderByType(taskId string, orderType string) (*task.TaskOrder, error) {
	var order task.TaskOrder
	result := dao.db.Where("task_id = ? and order_type = ?", taskId, orderType).Order("create_time DESC").Limit(1).Find(&order)
	if result.Error != nil {
		return nil, result.Error
	}
	if result.RowsAffected < 1 {
		return nil, errors.New("task id not found")
	}
	return &order, nil
}

func (dao *TaskOrderDao) DeleteOrderById(id uint) {
	var order task.TaskOrder
	result := dao.db.Where("id = ?", id).Delete(&order)
	if result.Error != nil {
		global.Logger.Error(result.Error.Error())
	}
}

func (dao *TaskOrderDao) CancelOrder(taskId string) error {
	lockId := uuid.New().String()
	result := dao.db.Model(&task.TaskOrder{}).
		Where(OrderStatusField+" = ? AND task_id = ?", OrderReady, taskId).
		Updates(map[string]any{
			LockIdField:      lockId,
			OrderStatusField: OrderCancel,
			LockTime:         time.Now(),
		})
	if result.Error != nil {
		return result.Error
	}
	if result.RowsAffected < 1 {
		return errors.New("cancel task order failed")
	}
	return nil
}
