package string_util

func ToPointer(str string) *string {
	return &str
}

func CoverNilString(str *string) string {
	if str == nil {
		return ""
	}
	return *str
}
