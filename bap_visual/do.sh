#!/bin/bash
# sed -i "s/proxy_pass __API_SERVICE__;/proxy_pass http:\/\/$BACKEND;/g" /etc/nginx/nginx.conf
nginx -g "daemon off;"

