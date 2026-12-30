# Build frontend/public-demo first. No private Python server or user files in this image.
FROM nginxinc/nginx-unprivileged:stable-alpine
COPY demo.conf /etc/nginx/conf.d/default.conf
COPY frontend/public-demo/ /srv/demo/
EXPOSE 8080

