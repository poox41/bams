package errs

type BizErr struct {
	code int
	msg  string
}

func NewBizErr(code int, msg string) BizErr {
	return BizErr{
		code: code,
		msg:  msg,
	}
}

func (err BizErr) Error() string {
	return err.msg
}
