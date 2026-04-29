package pool

import (
	"dap-scheduler/internal/common"
	"fmt"
	"sync"
)

var (
	statusPoolOnce sync.Once
	statusPool     *common.LimitGoroutine
)

func GetStatusPool() *common.LimitGoroutine {
	statusPoolOnce.Do(func() {
		fmt.Println("status update pool init")
		pool, err := common.CreateLimitGoroutine(10, 0)
		if err != nil {
			panic(err)
		}
		statusPool = pool
	})
	return statusPool
}
