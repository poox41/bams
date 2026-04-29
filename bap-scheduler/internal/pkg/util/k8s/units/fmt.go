package units

import (
	"errors"
	"strconv"
	"strings"
	"unicode"
)

const (
	ByteBin = 1 << (10 * iota)
	KilobyteBin
	MegabyteBin
	GigabyteBin
	TerabyteBin
	PetabyteBin
	ExabyteBin
)

const (
	BYTEDec     = 1
	KilobyteDec = 1000
	MegabyteDec = 1000 * 1000
	GigabyteDec = 1000 * 1000 * 1000
	TerabyteDec = 1000 * 1000 * 1000 * 1000
	PetabyteDec = 1000 * 1000 * 1000 * 1000 * 1000
	ExabyteDec  = 1000 * 1000 * 1000 * 1000 * 1000 * 1000
)

var invalidByteQuantityError = errors.New("byte quantity must be a positive integer with a unit of measurement like M, MB, MiB, G, GiB, or GB")

// ToBytes parses a string formatted by ByteSize as bytes. Note binary-prefixed and SI prefixed units both mean a base-2 units
// KB = K = KiB	= 1024
// MB = M = MiB = 1024 * K
// GB = G = GiB = 1024 * M
// TB = T = TiB = 1024 * G
// PB = P = PiB = 1024 * T
// EB = E = EiB = 1024 * P
func ToBytes(s string) (uint64, error) {
	num := TryParseNum(s)
	if num != nil {
		return *num, nil
	}
	s = strings.TrimSpace(s)
	s = strings.ToUpper(s)

	i := strings.IndexFunc(s, unicode.IsLetter)

	if i == -1 {
		return 0, invalidByteQuantityError
	}

	bytesString, multiple := s[:i], s[i:]
	bytes, err := strconv.ParseFloat(bytesString, 64)
	if err != nil || bytes < 0 {
		return 0, invalidByteQuantityError
	}

	switch multiple {
	case "EI", "EB", "EIB":
		return uint64(bytes * ExabyteBin), nil
	case "E":
		return uint64(bytes * ExabyteDec), nil
	case "PI", "PB", "PIB":
		return uint64(bytes * PetabyteBin), nil
	case "P":
		return uint64(bytes * PetabyteDec), nil
	case "TI", "TB", "TIB":
		return uint64(bytes * TerabyteBin), nil
	case "T":
		return uint64(bytes * TerabyteDec), nil
	case "GI", "GB", "GIB":
		return uint64(bytes * GigabyteBin), nil
	case "G":
		return uint64(bytes * GigabyteDec), nil
	case "MI", "MB", "MIB":
		return uint64(bytes * MegabyteBin), nil
	case "M":
		return uint64(bytes * MegabyteDec), nil
	case "KI", "KB", "KIB":
		return uint64(bytes * KilobyteBin), nil
	case "K":
		return uint64(bytes * KilobyteDec), nil
	case "B":
		return uint64(bytes), nil
	default:
		return 0, invalidByteQuantityError
	}
}

func TryParseNum(s string) *uint64 {
	i, err := strconv.ParseUint(s, 10, 64)
	if err == nil {
		return &i
	} else {
		return nil
	}
}
