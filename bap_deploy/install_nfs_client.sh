cd dap/nfs
rpm -Uvh *.rpm
rpm -Uvh rpcbind-0.2.0-47.el7.x86_64.rpm
rpm -Uvh quota*.rpm
rpm -Uvh quota-4.01-17.el7.x86_64.rpm
rpm -Uvh nfs-utils-1.3.0-0.61.el7.x86_64.rpm
NFS_IP=$1
MOUNT_DIR=/nfs
# 检测是否正常
showmount -e ${NFS_IP}
# 创建目录并挂载
mkdir -p ${MOUNT_DIR}
mount -t nfs -vvvv $1:$2 /nfs
echo "$1:$2 /nfs nfs  defaults 0 0" >> /etc/fstab
