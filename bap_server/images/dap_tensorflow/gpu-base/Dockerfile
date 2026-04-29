#FROM daocloud.io/daocloud/dap_tensorflow:latest-gpu
FROM tensorflow/tensorflow:latest-gpu-jupyter
RUN pip install jupyterlab -i https://pypi.tuna.tsinghua.edu.cn/simple
# 安装python3 kernel
#RUN add-apt-repository ppa:jonathonf/python-3.6 && \
#    apt-get update && \
#    apt-get install -y python3.6 && \
#    update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.5 1 && \
#    update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.6 2 && \
#    update-alternatives --config python3 && \
#    apt-get install -y python3-pip && \
#    python3 -m pip install ipykernel && \
#    python3 -m ipykernel install --user
RUN apt-get install -y python3-pip
RUN python3 -m pip install ipykernel && \
    python3 -m ipykernel install --user

# 安装R kernel
#COPY R-3.6.1.tar.gz /
#RUN cd / && tar -zxvf R-3.6.1.tar.gz
#RUN cd /R-3.6.1
#RUN ./configure && \
#    make && \
#    make install
#RUN apt-key adv --keyserver keyserver.ubuntu.com --recv-keys 51716619E084DAB9
#RUN echo "deb http://mirrors.tuna.tsinghua.edu.cn/CRAN/bin/linux/ubuntu bionic-cran35/" >> /etc/apt/sources.list
RUN apt-key adv --keyserver keyserver.ubuntu.com --recv-keys E298A3A825C0D65DFD57CBB651716619E084DAB9
RUN add-apt-repository 'deb https://cloud.r-project.org/bin/linux/ubuntu bionic-cran35/'
RUN apt-get update
RUN DEBIAN_FRONTEND=noninteractive apt-get install -y -q  r-base
RUN echo "install.packages('IRkernel')" >> install.R && \
    echo "IRkernel::installspec()" >> install.R && \
    echo "IRkernel::installspec(user = FALSE)" >> install.R && \
    Rscript install.R
# 安装scala kernel https://almond.sh/docs/quick-start-install
RUN apt-get install -y default-jdk
ENV JAVA_HOME /usr/lib/jvm/java-11-openjdk-amd64
ENV JRE_HOME ${JAVA_HOME}/jre
ENV CLASSPATH .:${JAVA_HOME}/lib:${JRE_HOME}/lib
ENV PATH ${JAVA_HOME}/bin:${SCALA_HOME}/bin:$PATH
ENV SCALA_VERSION=2.12.8
ENV ALMOND_VERSION=0.5.0
COPY coursier /
    # curl -Lo coursier https://git.io/coursier-cli && \
RUN bash /coursier bootstrap \
    -r jitpack \
    -i user -I user:sh.almond:scala-kernel-api_$SCALA_VERSION:$ALMOND_VERSION \
    sh.almond:scala-kernel_$SCALA_VERSION:$ALMOND_VERSION \
    -o almond && \
    ./almond --install
RUN echo "#!/usr/bin/env bash" >> /run_jupyter.sh && echo jupyter notebook \"\$\@\" >> /run_jupyter.sh
RUN chmod +x /run_jupyter.sh
WORKDIR /code