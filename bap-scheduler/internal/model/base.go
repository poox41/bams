package model

import (
	"net/http"
	"strconv"
	"time"

	"gorm.io/gorm"
)

// Predicate is a string that acts as a condition in the where clause
type Predicate string

type Base struct {
	Deleted    gorm.DeletedAt `gorm:"softDelete:flag"`
	CreateTime time.Time      `json:"created_time" gorm:"column:created_at;comment:创建时间"`
	UpdateTime *time.Time     `json:"updated_time" gorm:"column:updated_at;default:CURRENT_TIMESTAMP  on update current_timestamp;comment:修改时间"`
}

// BeforeCreate 将自增数字id改为uuid
// func (b *Base) BeforeCreate(tx *gorm.DB) error {
// 	if b.Id != "" {
// 		b.Id = uuid.New().String()
// 	}
// 	return nil
// }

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
