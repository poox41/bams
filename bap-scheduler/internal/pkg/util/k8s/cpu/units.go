package cpu

import (
	"errors"
	"strconv"
	"strings"
	"unicode"
)

var invalidUnits = errors.New("error cpu quantity")

func ToMill(s string) (uint64, error) {
	s = strings.TrimSpace(s)
	s = strings.ToUpper(s)

	i := strings.IndexFunc(s, unicode.IsLetter)

	var valueStr, multiple string
	if i == -1 {
		valueStr, multiple = s, ""
	} else {
		valueStr, multiple = s[:i], s[i:]
	}
	value, err := strconv.ParseFloat(valueStr, 64)
	if err != nil || value < 0 {
		return 0, invalidUnits
	}
	switch multiple {
	case "M":
		return uint64(value), nil
	case "":
		return uint64(value * 1000), nil
	default:
		return 0, invalidUnits
	}
}
