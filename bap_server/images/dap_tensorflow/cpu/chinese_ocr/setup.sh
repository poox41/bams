pip install numpy scipy matplotlib pillow -i https://pypi.douban.com/simple
pip install easydict opencv-python keras h5py PyYAML -i https://pypi.douban.com/simple
pip install cython==0.24 -i https://pypi.douban.com/simple

# for gpu
#pip install tensorflow-gpu==1.8.0 -i https://pypi.douban.com/simple
#chmod +x ./ctpn/lib/utils/make.sh
#cd ./ctpn/lib/utils/ && ./make.sh

# for cpu
#pip install tensorflow==1.8.0 -i https://mirrors.aliyun.com/pypi/simple/
chmod +x ./ctpn/lib/utils/make_cpu.sh
cd ./ctpn/lib/utils/ && ./make_cpu.sh