package discovery

func (s *service) ListService() (map[string]string, error) {
	return s.ser.GetServices(), nil
}

func (s *service) CreateService(serviceName, serviceHost string) error {
	s.ser.SetServiceList(serviceName, serviceHost)
	return s.d.ReloadConfig(s.ser.GetServices())
}
