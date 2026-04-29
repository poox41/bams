package order

import (
	orderDao "dap-scheduler/internal/dao/order"
	"dap-scheduler/internal/global"
	"dap-scheduler/internal/global/pool"
	"dap-scheduler/internal/model/task"
	"dap-scheduler/internal/pkg/util"
	"runtime/debug"
	"sync"
)

var orderLock sync.Mutex

func HandleTaskOrder() {
	// 防止定时程序重复运行导致的问题
	if !orderLock.TryLock() {
		global.Logger.Info("another order processor is running, skip TaskOrder")
		return
	}
	defer func() {
		orderLock.Unlock()
		if r := recover(); r != nil {
			stack := string(debug.Stack())
			if errStr, ok := r.(string); ok {
				global.Logger.Error("task order handler catch a panic:" + errStr + "\n" + stack)
			} else if err, ok := r.(error); ok {
				global.Logger.Error("task order handler catch a panic:" + util.ErrorUnwrap(err) + "\n" + stack)
			}
		}
	}()
	start()
}

func start() {
	orderDao := orderDao.GetTaskOrderDao()
	for true {
		orders, err := orderDao.ReadyOrder(1)
		if err != nil {
			global.Logger.Error("get order failed, finish order loop")
			break
		}
		if len(orders) < 1 {
			break
		}
		order := orders[0]
		executeorder(order)
	}

}

func executeorder(order task.TaskOrder) {
	orderPool := pool.GetOrderPool()
	taskType := order.TaskType
	// 放到pool中异步执行,当pool中满时，应该阻塞当前协程
	switch taskType {
	case task.Job:
		orderPool.AddNewFun(func(param any) {
			orderP := util.TypeTrans[task.TaskOrder](param)
			processJob(orderP.ID, orderP.TaskId, orderP.OrderType, orderP.RequestData)
		}, order)
	case task.Deployment:
		orderPool.AddNewFun(func(param any) {
			orderP := util.TypeTrans[task.TaskOrder](param)
			processDeployment(orderP.ID, orderP.TaskId, orderP.OrderType, orderP.RequestData)
		}, order)
	}
}
