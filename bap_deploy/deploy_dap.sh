
## 镜像，代码文件配置项
export DAP_BASE_IMAGE_FILE="dap_base_images.txt"
export DAP_DEPLOY_IMAGE_FILE="dap_deploy_images.txt"
export DAP_CODE_FILE="dap_code.txt"

# 项目文件保存路径
export DAP_SAVE_PATH="/tmp/dap"

## 部署时更改的环境变量
# 镜像仓地址,用户名,密码
export REGISTRY="10.29.114.26"
export REG_USER="admin"
export REG_PWD="changeme"

# NFS 配置
# 运行访问 nfs server 的网段
export NFS_SERVER_SEGMENT="10.23.22.0/24"
# nfs server 地址
export NFS_SERVER="10.23.22.62"
# nfs 存储路径
export NFS_DIRECTORY="/Nfs-data"


# 部署K8s配置
# 项目部署的namespace
export NAMESPACE="dap-system"
# 是否使用了 DX_INSIGHT插件
export DX_INSIGHT="false"
# K8s 集群IP数组
export K8S_CLUSTER_IPS=(10.70.12.11 10.70.12.12 10.70.12.13)
export K8S_CLUSTER_GPU_IPS=(10.70.12.11 10.70.12.12 10.70.12.13)
# k8s master节点IP
export K8S_MASTER_IP="10.70.8.11"

# 需要接入外部数据库时修改
export DATABASE_MYSQL_URL="mysql"
export ETCD_URL="etcd0"

# 准备工作
function while_read_LINE_bottm(){
local line_array=()
while read LINE;do
if [[ -z "$LINE" ]] || [[ "$LINE" =~ ^#.* ]]
then
   continue
else
  line_array+=($LINE)
fi
done < $1
echo ${line_array[@]}
}

# 常改变的项目 更改版本号
images_dap_deploy=($(while_read_LINE_bottm $DAP_DEPLOY_IMAGE_FILE))
# dap 依赖镜像
images_dap=($(while_read_LINE_bottm $DAP_BASE_IMAGE_FILE))
# dap项目
project_list=($(while_read_LINE_bottm $DAP_CODE_FILE))


# clone 代码
function save_code(){
  echo "start save code"
  cd $1

  # clone并压缩代码
  for project in ${project_list[@]};do
    echo "clone git@gitlab.daocloud.cn:iog/aqp/${project}.git"
    git clone git@gitlab.daocloud.cn:iog/aqp/${project}.git
  done
}

# 保存镜像
function save_images(){
  echo "start save images"
  cd $1
  for imageName in ${images_dap[@]};do
    echo "docker pull 10.70.12.9/daocloud/$imageName"
    docker pull 10.70.12.9/daocloud/$imageName
    docker save -o ${imageName%%:*}-${imageName##*:}.tar.gz 10.70.12.9/daocloud/$imageName
  done

  for imageName in ${images_dap_deploy[@]};do
    echo "docker pull 10.70.12.9/dap-system/$imageName"
    docker pull 10.70.12.9/dap-system/$imageName
    docker save -o ${imageName%%:*}-${imageName##*:}.tar.gz 10.70.12.9/dap-system/$imageName
  done
}

function save_main(){
    #decision_path=$(cd `dirname $0`;pwd)
    #echo $decision_path
    mkdir -p $DAP_SAVE_PATH/{code,image}
    echo "start save ..."
    save_code $DAP_SAVE_PATH/code
    save_images $DAP_SAVE_PATH/image
    echo "end"
}


# 解压镜像
function load_images(){
  echo "start load images"
	ls $1| grep tar.gz | while read line; do
    echo "the docker images tar file is : ${line}"
    docker load -i ${line}
  done
}

# 推送镜像到镜像仓
function push_images(){
  docker login ${REGISTRY} --username=${REP_USER} ----password-stdin=${REG_PWD}
  # dap_deploy 打latest标签
  for imageName in ${images_dap_deploy[@]};do
    echo "10.70.12.9/dap-system/${imageName} ${REGISTRY}/daocloud/${imageName}"
    docker tag  10.70.12.9/dap-system/${imageName} ${REGISTRY}/daocloud/${imageName}
    docker push ${REGISTRY}/daocloud/${imageName}
    # 打latest标签
    docker tag  10.70.12.9/dap-system/${imageName} ${REGISTRY}/daocloud/${imageName%%:*}:latest
    docker push ${REGISTRY}/daocloud/${imageName%%:*}:latest
  done
  # dap 依赖镜像正常打标签
  for imageName in ${images_dap[@]};do
    echo "10.70.12.9/daocloud/${imageName} ${REGISTRY}/daocloud/${imageName}"
    docker tag  10.70.12.9/daocloud/${imageName} ${REGISTRY}/daocloud/${imageName}
    docker push ${REGISTRY}/daocloud/${imageName}
  done
}

function load_main(){
  	#decision_path=$(cd `dirname $0`;pwd)
    echo "start load ..."
    load_images $DAP_SAVE_PATH/image
    push_images
    echo "end"
}


# 安装Nfs服务端
function install_nfs_service(){
  cd $1
  # 安装 nfs server 并挂载到 /nfs 目录
	sh $1/install_nfs_server.sh ${NFS_SERVER_SEGMENT} ${NFS_SERVER} ${NFS_DIRECTORY}
}

# 安装Nfs客户端
function install_nfs_client(){
  echo "install nfs client ..."
  sh $1/install_nfs_client.sh ${NFS_SERVER} ${NFS_DIRECTORY}
}

# 部署Mysql
function deploy_mysql(){
	echo "deploy mysql ..."
	cd $1/dap
	# 创建数据挂载目录
	mkdir -p /nfs/dap/mysql
	#sed -i "s/\/data\/dap\/mysql/$mysql_data_dir/g" mysql.yaml
	# 修改源文件创建
	sed -i "s/10.70.12.9/${REGISTRY}/g" mysql.yaml && kubectl apply -f mysql.yaml --namespace=${NAMESPACE}
}


#修改prometheus config 文件
function edit_prometheus_config(){
  echo "dedit prometheus config ..."
  cd $1/prometheus
	# 修改prometheus的targets
	if [ $DX_INSIGHT != "true" ]
	then
	  prometheus_targets_ip=""
		for cip in ${K8S_CLUSTER_IPS[@]}
		do
		  prometheus_targets_ip=${prometheus_targets_ip},${cip}:9100
		done
	sed -i "s/10.70.12.11:9100,10.70.12.12:9100,10.70.12.13:9100/${prometheus_targets_ip#,}/g" config-map.yaml
	fi

	# 修改nvidia-exporter的targets
	nvidia_targets_ip=""
  for cip in ${K8S_CLUSTER_GPU_IPS[@]}
  do
  nvidia_targets_ip=${nvidia_targets_ip},${cip}:9400
  done
	sed -i "s/10.70.12.11:9400,10.70.12.12:9400,10.70.12.13:9400/${nvidia_targets_ip#,}/g" config-map.yaml

	echo "dedit prometheus config complete"
}

# 修改prometheus rbac 文件
function edit_prometheus_rbac(){
  echo "dedit prometheus rbac ..."
	cd $1/prometheus
	echo "dedit prometheus rbac complete"
}

# 部署prometheus
function deploy_prometheus(){
	echo "--- deployment prometheus loading ---"
	cd $1/prometheus
	# 修改config文件
	edit_prometheus_config $1
	# 修改rbac文件
	edit_prometheus_rbac $1
	# 修改prometheus部署文件的镜像仓

	# TODO 注意：gpu监控需要在GPU节点打标签
  # kubectl label node nodename hardware-type=NVIDIAGPU
  ls | grep yaml | while read line
  do
      sed -i "s/10.70.12.9/${REGISTRY}/g" $line
	done
    # 更改部署的命名空间
	sed -i "s/dap-system/${NAMESPACE}/g" prometheus.sh
	# 使用脚本部署
	sh prometheus.sh
	echo "--- deployment prometheus complete ---"

}

function edit_deploy_dap(){
  echo "edit deploy dap  ..."
	cd $1/dap
	# DATABASE_MYSQL_URL
	sed -i "s/mysql/${DATABASE_MYSQL_URL}/g" dap-server.yaml
	# ETCD_URL
	sed -i "s/etcd0/${ETCD_URL}/g" dap-server.yaml
	# K8S_MASTER_IP
	sed -i "s/10.70.8.11/${K8S_MASTER_IP}/g" dap-server.yaml
	# SQL
  sed -i "s/10.70.8.11/${K8S_MASTER_IP}/g" init.sql
	# REGISTRY
	sed -i "s/10.70.12.9/${REGISTRY}/g" dap-server.yaml
	# namespace
	sed -i "s/dap-system/${NAMESPACE}/g" dap-server.yaml
	echo "edit dap server complete"
}


function deploy_dap(){
  echo "--- start deploy ---"
	cd $1/dap
	# 创建服务挂载的目录
	mkdir -p /nfs/dap/data
	# 替换信息
	edit_deploy_dap $1

	# 使用脚本部署
	# 更改部署使用的镜像仓
	ls | grep yaml | while read line
  do
	  sed -i "s/10.70.12.9/${REGISTRY}/g" $line
	done
	# 更改部署的命名空间
	sed -i "s/dap-system/${NAMESPACE}/g" deployment_project.sh
	sh deployment_project.sh
	echo "--- deploy complete ---"
}


function deploy_seletor_help(){
    echo
    echo "--- 请按指引，选择需要部署的服务 ---"
    echo "安装Nfs服务端请输入：1"
    echo "安装Nfs客户端请输入：2"
    echo "安装Mysql数据库请输入：3"
    echo "部署prometheus监控服务请输入：4"
    echo "部署dap服务请输入：5"
    echo "退出请输入：q"
    echo "---   ---"
    echo

}

function deploy_main(){
  	decision_path=$(cd `dirname $0`;pwd)
    echo $decision_path
    deploy_seletor_help

    while true;do
    if read -t 300 -p "请输入需要部署的步骤编号：" step
    then
        # 部署数据库
        if [ $step == "1" ]
        then
            install_nfs_service $decision_path
        elif [ $step == "2" ]
        then
            install_nfs_client $decision_path
        elif [ $step == "3" ]
        then
            deploy_mysql $decision_path
        elif [ $step == "4" ]
        then
            # 部署监控
            deploy_prometheus $decision_path
        elif [ $step == "5" ]
        then
            # 部署dap服务
            deploy_dap $decision_path
        elif [ $step == "q" ]
        then
            echo "exit"
            exit
        else
            deploy_seletor_help
        fi
    else
        echo
        echo "Sorry, too slow"
        exit
    fi
    done
}

function check_deploy_main(){
  	decision_path=$(cd `dirname $0`;pwd)
    echo "start check ..."
    cd $decision_path
    python3 post_check.py

}
function pre_check_deploy_main(){
  	decision_path=$(cd `dirname $0`;pwd)
    echo "start pre check ..."
    cd $decision_path
    python3 pre_check.py
}

function help_mag(){
   echo "help information："
   echo "  -s  --save         Save the code and image of the dap project"
   echo "  -l  --load         Load the compressed image and push to the image repository"
   echo "  -d  --deploy       Deploy the dap project"
   echo "  -h  --help         help information"
}


if  [ ! $1 ] || [ $1 == "--help" ] || [ $1 == "-h" ]
then
  help_mag
elif [ $1 == "--save" ] || [ $1 == "-s" ]
then
  echo "save dap project"
  save_main
elif [ $1 == "--load" ] || [ $1 == "-l" ]
then
  echo "load dap project"
  load_main
elif [ $1 == "--deploy" ] || [ $1 == "-d" ]
then
  echo "deployment dap project"
  deploy_main
else
  help_mag
fi
