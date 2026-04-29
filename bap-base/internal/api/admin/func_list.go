package admin

import (
	"net/http"

	"github.com/daocloud/dap-base/internal/code"
	"github.com/daocloud/dap-base/internal/pkg/core"
	"github.com/daocloud/dap-base/internal/service/admin"
)

type listRequest struct {
	Username string `form:"username"` // 用户名
	Page     string `form:""`
}

type listData struct {
	Id        string  `json:"id"`         // ID
	Username  string  `json:"username"`   // 用户名
	CreatedAt float64 `json:"created_at"` // 创建时间
	UpdatedAt float64 `json:"updated_at"` // 更新时间
}

type listResponse struct {
	Data        []listData `json:"data"`
	TotalPage   int        `json:"total_page"`
	CurrentPage int        `json:"current_page"`
	TotalCount  int64      `json:"total_count"`
}

// List 管理员列表
// @Summary 管理员列表
// @Description 管理员列表
// @Tags API.admin
// @Accept application/x-www-form-urlencoded
// @Produce json
// @Param page query int true "第几页" default(1)
// @Param page_size query int true "每页显示条数" default(10)
// @Param username query string false "用户名"
// @Param nickname query string false "昵称"
// @Param mobile query string false "手机号"
// @Success 200 {object} listResponse
// @Failure 400 {object} code.Failure
// @Router /api/admin [get]
// @Security LoginToken
func (h *handler) List() core.HandlerFunc {
	return func(c core.Context) {
		req := new(listRequest)
		res := new(listResponse)
		if err := c.ShouldBindForm(req); err != nil {
			c.AbortWithError(core.Error(
				http.StatusBadRequest,
				code.ParamBindError,
				code.Text(code.ParamBindError)).WithError(err),
			)
			return
		}

		ser := admin.SearchData{
			Username: req.Username,
		}

		adminList, err := h.service.PageList(c, &ser)
		if err != nil {
			c.AbortWithError(core.Error(
				http.StatusBadRequest,
				code.ParamBindError,
				code.Text(code.ParamBindError)).WithError(err),
			)
			return
		}

		for _, obj := range adminList {
			res.Data = append(res.Data, listData{
				Id:        obj.Id,
				Username:  obj.Username,
				CreatedAt: obj.CreatedAt,
				UpdatedAt: obj.UpdatedAt,
			})
		}
		res.TotalCount, _ = h.service.Count(c, &ser)
		c.Payload(res)
	}
}
