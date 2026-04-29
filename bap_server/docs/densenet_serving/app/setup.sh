pip install numpy scipy matplotlib pillow -i https://mirrors.aliyun.com/pypi/simple/
pip install easydict opencv-python keras h5py PyYAML -i https://mirrors.aliyun.com/pypi/simple/
pip install cython==0.24 -i https://mirrors.aliyun.com/pypi/simple/

# for gpu
# pip install tensorflow-gpu==1.3.0
# chmod +x ./ctpn/lib/utils/make.sh
# cd ./ctpn/lib/utils/ && ./make.sh

# for cpu
pip install tensorflow==1.8.0 -i https://mirrors.aliyun.com/pypi/simple/
chmod +x ./ctpn/lib/utils/make_cpu.sh
cd ./ctpn/lib/utils/ && ./make_cpu.sh
