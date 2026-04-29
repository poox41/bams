#!/usr/bin/env bash
#cp /etc/nginx/nginx-base.conf /etc/nginx/conf.d/default.conf
sed -i "s#VUE_APP_API_URL#${VUE_APP_API_URL-dadp-api:8000}#g" /etc/nginx/conf.d/default.conf

# cp -r ./dist/* /usr/share/nginx/html/
nginx -g 'daemon off;'
