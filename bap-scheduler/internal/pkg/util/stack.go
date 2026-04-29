package util

import (
	"fmt"
	"runtime"
)

func GetStackInfo() string {
	buf := make([]byte, 128)
	n := runtime.Stack(buf, false)
	stack := fmt.Sprintf("%s", buf[:n])
	return stack
}
