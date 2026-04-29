FROM m.daocloud.io/docker.io/library/node:13 as dist

WORKDIR /app

ADD package.json .
RUN npm config set disturl https://npmmirror.com/dist --global
RUN npm config set sass_binary_site https://npmmirror.com/mirrors/node-sass/
RUN npm config set phantomjs_cdnurl http://npmmirror.com/mirrors/phantomjs
RUN npm config set ELECTRON_MIRROR http://npmmirror.com/mirrors/electron/
RUN npm config set registry https://registry.npmmirror.com/

RUN npm cache clean -f
RUN npm install

ADD . .

RUN npm run build:prod

FROM m.daocloud.io/docker.io/library/nginx:1.13

COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=dist /app/dist /usr/share/nginx/html

EXPOSE 80

COPY do.sh /
RUN chmod +x do.sh
ENV BACKEND=''

ENTRYPOINT ["/do.sh"]
