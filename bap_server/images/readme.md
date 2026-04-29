## 对该文件夹 images 的说明

####目录结构为:

\images  
\----<image-name>  
\--------<image-tag>  
\------------Dockerfile  
\------------docker_build.sh      

#### 说明
docker_build.sh是为了让其他人能迅速构建进行，只需要 sh docker_build.sh即可构建出镜像
```
docker _build.sh文件放构建镜像的命令 比如 docker build -t daocloud.io/daocloud/<image-name>:<image-tag> .
```
