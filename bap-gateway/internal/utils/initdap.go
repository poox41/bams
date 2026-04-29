package utils

import (
	"bytes"
	"fmt"
	"os/exec"

	"github.com/daocloud/dap-gateway/configs"
)

func init() {
	// 修改前端文件的服务IP
	cmd1 := exec.Command("/bin/bash", "-c",
		fmt.Sprintf("for i in `ls /usr/share/nginx/html/js`;do sed -i \"s#192.168.130.30:8081#%s#g\" /usr/share/nginx/html/js/$i;done;", configs.Get().ServerHost))
	var out bytes.Buffer
	cmd1.Stderr = &out
	if err := cmd1.Run(); err != nil {
		fmt.Println(out.String())
		//log.Fatal(err)
	}
}
