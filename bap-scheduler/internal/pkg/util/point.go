package util

func ToPointer[V any](v V) *V {
	return &v
}

func TypeTrans[T any](a any) *T {
	if as, ok := a.(T); ok {
		return &as
	}
	return nil
}
