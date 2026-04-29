package util

import (
	"errors"
	"runtime/debug"
	"strings"
)

func ErrorUnwrap(err error) string {
	var builder strings.Builder
	builder.WriteString(err.Error())
	if err := errors.Unwrap(err); err != nil {
		builder.WriteString(";" + err.Error())
	}
	return builder.String()
}

func RecoverInfo(r any) string {
	stack := string(debug.Stack())
	if errStr, ok := r.(string); ok {
		return errStr + "\n" + stack
	} else if err, ok := r.(error); ok {
		return ErrorUnwrap(err) + "\n" + stack
	}
	return stack
}
