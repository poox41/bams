FROM 10.70.12.140:31749/dap-system/node:14.13.0  as dist

WORKDIR /app

ADD package.json .
RUN npm config set disturl https://npmmirror.com/dist --global
RUN npm config set sass_binary_site https://npmmirror.com/mirrors/node-sass/
RUN npm config set phantomjs_cdnurl http://npmmirror.com/mirrors/phantomjs
RUN npm config set ELECTRON_MIRROR http://npmmirror.com/mirrors/electron/
RUN npm config set registry https://registry.npmmirror.com/
RUN npm install

ADD . .

RUN npm run build:prod

FROM 10.70.12.140:31749/dap-system/nginx:latest

COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=dist /app/dist /usr/share/nginx/html

EXPOSE 80

COPY do.sh /
RUN chmod +x do.sh
ENV BACKEND=''

ENTRYPOINT ["/do.sh"]
