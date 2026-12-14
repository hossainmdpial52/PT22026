# Use the official lightweight Nginx image
FROM nginx:alpine

# Use our own Nginx configuration (serves the website and forwards /api/ to the backend)
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy the website files into the folder where Nginx serves files
COPY index.html style.css script.js /usr/share/nginx/html/

# Nginx listens on port 80 inside the container
EXPOSE 80