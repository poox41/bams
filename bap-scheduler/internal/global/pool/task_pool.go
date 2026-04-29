package pool

import (
	"dap-scheduler/internal/common"
	"fmt"
	"sync"
)

var (
	orderPoolOnce sync.Once
	taskPool      *common.LimitGoroutine
)

func GetOrderPool() *common.LimitGoroutine {
	orderPoolOnce.Do(func() {
		fmt.Println("task pool init")
		pool, err := common.CreateLimitGoroutine(10, 0)
		if err != nil {
			panic(err)
		}
		taskPool = pool
	})
	return taskPool
}
