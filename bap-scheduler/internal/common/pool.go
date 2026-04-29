package common

import (
	"errors"
	"fmt"
	"strconv"
)

type InternalFun struct {
	fun   func(param any)
	param any
}

type LimitGoroutine struct {
	poolSize   int
	bufferSize int
	funChan    chan InternalFun
}

func CreateLimitGoroutine(poolSize int, bufferSize int) (*LimitGoroutine, error) {
	if poolSize < 1 {
		return nil, errors.New("poolSize must > 0")
	}
	funChan := make(chan InternalFun, bufferSize)
	for i := 0; i < poolSize; i++ {
		newGoroutine(funChan, i)
	}
	return &LimitGoroutine{
		poolSize:   poolSize,
		funChan:    funChan,
		bufferSize: bufferSize,
	}, nil
}

func (l LimitGoroutine) AddNewFun(fun func(param any), param any) {
	l.funChan <- InternalFun{
		fun:   fun,
		param: param,
	}
}

func (l LimitGoroutine) BufferLen() int {
	return len(l.funChan)
}

func newGoroutine(taskChan chan InternalFun, no int) {
	go func() {
		for {
			select {
			case fun := <-taskChan:
				runFunc(fun, no)
			}
		}
	}()
}

func runFunc(fun InternalFun, no int) {
	defer func() {
		if r := recover(); r != nil {
			fmt.Println("goroutine(no:"+strconv.Itoa(no)+") recover a panic:", r)
		}
	}()
	param := fun.param
	fun.fun(param)
}
