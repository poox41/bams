package model

import (
	"net/http"
	"strconv"
	"strings"

	"github.com/google/uuid"
	"gorm.io/gorm"
)

// Predicate is a string that acts as a condition in the where clause
type Predicate string

var (
	EqualPredicate              = Predicate("=")
	NotEqualPredicate           = Predicate("<>")
	GreaterThanPredicate        = Predicate(">")
	GreaterThanOrEqualPredicate = Predicate(">=")
	SmallerThanPredicate        = Predicate("<")
	SmallerThanOrEqualPredicate = Predicate("<=")
	LikePredicate               = Predicate("LIKE")
)

type Base struct {
	Id        string  `json:"id" gorm:"column:id;primary_key;size:36;comment:主键id"`
	CreatedAt float64 `json:"created_at" gorm:"column:created_at;comment:创建时间"`
	UpdatedAt float64 `json:"updated_at" gorm:"column:updated_at;comment:修改时间"`
	DeletedAt float64 `json:"deleted_at" gorm:"column:deleted_at;comment:删除时间"`
	IsDeleted bool    `json:"is_delete" gorm:"column:is_deleted;index;comment:是否被删除"`
}

// 将自增数字id改为uuid
func (b *Base) BeforeCreate(tx *gorm.DB) error {
	if b.Id != "" {
		b.Id = strings.Replace(uuid.New().String(), "-", "", -1)
	}
	return nil
}

type Paginate struct {
	TotalPage   int
	Limit       int
	Count       int64
	CurrentPage int
}

func (p *Paginate) Paginatiton(r *http.Request) func(db *gorm.DB) *gorm.DB {
	page, _ := strconv.Atoi(r.URL.Query().Get("page"))
	if page == 0 {
		page = 1
	}

	limit, _ := strconv.Atoi(r.URL.Query().Get("limit"))
	switch {
	case limit > 100:
		limit = 100
	case limit <= 0:
		limit = 10
	}

	offset := (page - 1) * limit

	return func(db *gorm.DB) *gorm.DB {
		return db.Offset(offset).Limit(limit)
	}
}

func (p *Paginate) Data() {

}
