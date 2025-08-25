# Dashboard Container
FROM nginx:alpine

# Copy custom nginx config
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy dashboard files
COPY index.html /usr/share/nginx/html/

# Create directories for mounted volumes
RUN mkdir -p /usr/share/nginx/html/workspace \
    && mkdir -p /usr/share/nginx/html/logs

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
