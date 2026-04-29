FROM daocloud.io/library/node:13 as dist

WORKDIR /app

ADD package.json .
RUN npm config set disturl https://npm.taobao.org/dist --global
RUN npm config set sass_binary_site https://npm.taobao.org/mirrors/node-sass/
RUN npm config set phantomjs_cdnurl http://npm.taobao.org/mirrors/phantomjs
RUN npm config set ELECTRON_MIRROR http://npm.taobao.org/mirrors/electron/
RUN npm config set registry https://registry.npm.taobao.org
RUN npm install

ADD . .

RUN npm run build:prod

FROM daocloud.io/library/nginx:1.13

COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=dist /app/dist /usr/share/nginx/html

EXPOSE 80

COPY do.sh /
RUN chmod +x do.sh
ENV BACKEND=' '

ENTRYPOINT ["/do.sh"]