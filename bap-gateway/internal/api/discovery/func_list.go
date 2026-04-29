package discovery

import (
	"net/http"

	"github.com/daocloud/dap-gateway/internal/code"
	"github.com/daocloud/dap-gateway/internal/pkg/core"
	"github.com/daocloud/dap-gateway/internal/pkg/validation"
)

type listData struct {
	ServiceName string `json:"serviceName"` // ID
	ServiceHost string `json:"serviceHost"` // 用户名
}

type listResponse struct {
	Data []listData `json:"data"`
}

type CreateServiceResponse struct {
	Data string `json:"data"`
}

// List 服务列表
// @Summary 服务列表
// @Description 服务列表
// @Tags API.discovery
// @Accept application/json
// @Produce json
// @Success 200 {object} listResponse
// @Failure 400 {object} code.Failure
// @Router /api/admin [get]
// @Security LoginToken
func (h *handler) List() core.HandlerFunc {
	return func(c core.Context) {
		res := new(listResponse)
		res.Data = []listData{}
		svcData, err := h.service.ListService()
		if err != nil {
			c.AbortWithError(core.Error(
				http.StatusBadRequest,
				code.ParamBindError,
				validation.Error(err)).WithError(err),
			)
			return
		}
		for k, v := range svcData {
			res.Data = append(res.Data, listData{
				ServiceName: k,
				ServiceHost: v,
			})
		}
		c.Payload(res)
	}
}

// List 服务列表
// @Summary 服务列表
// @Description 服务列表
// @Tags API.discovery
// @Accept application/json
// @Produce json
// @Success 200 {object} listResponse
// @Failure 400 {object} code.Failure
// @Router /api/admin [get]
// @Security LoginToken
func (h *handler) CreateService() core.HandlerFunc {
	return func(c core.Context) {
		res := new(CreateServiceResponse)
		req := new(listData)
		res.Data = "success"
		if err := c.ShouldBindJSON(req); err != nil {
			c.AbortWithError(core.Error(
				http.StatusBadRequest,
				code.ParamBindError,
				validation.Error(err)).WithError(err),
			)
			return
		}
		if err := h.service.CreateService(req.ServiceName, req.ServiceHost); err != nil {
			c.AbortWithError(core.Error(
				http.StatusBadRequest,
				code.DiscoveryCreateServiceError,
				validation.Error(err)).WithError(err),
			)
			return
		}

		c.Payload(res)
	}
}
