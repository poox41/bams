FROM daocloud.io/daocloud/dap_tensorflow:latest
RUN pip install jupyterlab
# 安装python3 kernel
RUN add-apt-repository ppa:jonathonf/python-3.6 && \
    apt-get update && \
    apt-get install -y python3.6 && \
    update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.5 1 && \
    update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.6 2 && \
    update-alternatives --config python3 && \
    apt-get install -y python3-pip && \
    python3 -m pip install ipykernel && \
    python3 -m ipykernel install --user
# 安装R kernel
RUN echo "deb http://mirrors.tuna.tsinghua.edu.cn/CRAN/bin/linux/ubuntu xenial/" >> /etc/apt/sources.list && \
    apt-key adv --keyserver keyserver.ubuntu.com --recv-keys 51716619E084DAB9 && \
    apt-get update && \
    apt-get install -y  r-base && \
    echo "install.packages('IRkernel')" >> install.R && \
    echo "IRkernel::installspec()" >> install.R && \
    echo "IRkernel::installspec(user = FALSE)" >> install.R && \
    Rscript install.R
# 安装scala kernel

RUN apt-get install -y default-jdk
ENV JAVA_HOME /usr/lib/jvm/java-8-openjdk-amd64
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
WORKDIR /code