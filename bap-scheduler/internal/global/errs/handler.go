package errs

import (
	"dap-scheduler/internal/global"
	"github.com/gin-gonic/gin"
	"net/http"
	"runtime/debug"
)

func Recover(c *gin.Context) {
	defer func() {
		if r := recover(); r != nil {
			if bizErr, ok := r.(BizErr); ok {
				c.JSON(bizErr.code, gin.H{
					"msg": bizErr.Error(),
				})
			} else {
				//打印错误堆栈信息
				errMsg := errorToString(r)
				global.Logger.Error(errMsg)
				debug.PrintStack()
				//封装通用json返回
				c.JSON(http.StatusInternalServerError, gin.H{
					"msg": errMsg,
				})
			}
			//终止后续接口调用，不加的话recover到异常后，还会继续执行接口里后续代码
			c.Abort()
		}
	}()
	//加载完 defer recover，继续后续接口调用
	c.Next()
}

// recover错误，转string
func errorToString(r interface{}) string {
	switch v := r.(type) {
	case error:
		return v.Error()
	default:
		return r.(string)
	}
}
