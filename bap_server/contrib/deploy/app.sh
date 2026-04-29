#!/bin/bash

cp /etc/nginx/nginx-base.conf /etc/nginx/conf.d/default.conf
#sed -i "s#K8S_DASHBOARD_URL#${K8S_DASHBOARD_URL-127.0.0.1:80}#g" /etc/nginx/conf.d/default.conf
sed -i "s#{{API_BACKEND_PORT}}#${API_BACKEND_PORT-8000}#g" /etc/nginx/conf.d/default.conf
sed -i "s#{{UI_PORT}}#${UI_PORT-8080}#g" /etc/nginx/conf.d/default.conf
sed -i "s#{{PROMETHEUS_API}}#${PROMETHEUS_API-127.0.0.1:8080}#g" /etc/nginx/conf.d/default.conf
sed -i "s#{{DAP_MANAGER_SERVER_ADDRESS}}#${DAP_MANAGER_SERVER_ADDRESS-127.0.0.1:8088}#g" /etc/nginx/conf.d/default.conf


cat > /etc/supervisord.conf <<-EOF

[supervisord]
nodaemon=true

EOF

if [[ "$@" = *"ui"* ]] ; then
cat >> /etc/supervisord.conf <<-EOF

[program:app_nginx]
command=/usr/sbin/nginx -g "daemon off;"
autorestart=true
startsecs=0
stderr_logfile=/dev/stderr
stderr_logfile_maxbytes=0
stdout_logfile=/dev/stdout
stdout_logfile_maxbytes=0

EOF
fi

if [[ "$@" = *"app"* ]] ; then
cat >> /etc/supervisord.conf <<-EOF

[program:app]
command=/usr/local/bin/app
autorestart=true
startsecs=0
stderr_logfile=/dev/stderr
stderr_logfile_maxbytes=0
stdout_logfile=/dev/stdout
stdout_logfile_maxbytes=0
EOF
fi



if [[ "$@" = *"worker"* ]] ; then
cat >> /etc/supervisord.conf <<-EOF

[program:worker]
command=/usr/local/bin/worker
autorestart=true
startsecs=0
stderr_logfile=/dev/stderr
stderr_logfile_maxbytes=0
stdout_logfile=/dev/stdout
stdout_logfile_maxbytes=0
EOF
fi


exec /usr/bin/supervisord
