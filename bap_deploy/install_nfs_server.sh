cd dap/nfs
rpm -Uvh *.rpm
rpm -Uvh rpcbind-0.2.0-47.el7.x86_64.rpm
rpm -Uvh quota*.rpm
rpm -Uvh quota-4.01-17.el7.x86_64.rpm
rpm -Uvh nfs-utils-1.3.0-0.61.el7.x86_64.rpm
mkdir -p $3
echo "创建文件夹$3"
echo "$3   $1(rw,sync,no_root_squash,no_subtree_check)" > /etc/exports
cat /etc/exports
exportfs -r
systemctl enable rpcbind.service
systemctl enable nfs-server.service
systemctl start rpcbind.service
systemctl start nfs-server.service
NFS_IP=$2
MOUNT_DIR=/nfs
# 检测是否正常
showmount -e ${NFS_IP}
# 创建目录并挂载
mkdir -p ${MOUNT_DIR}
mount -t nfs -vvvv $2:$3 /nfs
echo "$2:$3 /nfs nfs  defaults 0 0" >> /etc/fstab
