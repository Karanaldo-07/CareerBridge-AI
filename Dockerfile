# Build frontend/public-demo first. No private Python server or user files in this image.
FROM nginxinc/nginx-unprivileged:stable-alpine@sha256:f5116ed4606f3eb015dd4a8e28cb9b351476dc0ad4bc6e9f93b19cec130cdf03
COPY demo.conf /etc/nginx/conf.d/default.conf
COPY frontend/public-demo/ /srv/demo/
EXPOSE 8080
