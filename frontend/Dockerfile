FROM nginxinc/nginx-unprivileged:1.27-alpine

# Copy static frontend into Nginx html directory
COPY index.html /usr/share/nginx/html/index.html

# Unprivileged Nginx listens on 8080 by default; we'll map it to 3000 externally
EXPOSE 8080

CMD ["nginx", "-g", "daemon off;"]

