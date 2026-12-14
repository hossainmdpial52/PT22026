# Use the official lightweight Nginx image as the base
FROM nginx:alpine

# Copy our website files into the folder where Nginx serves files
COPY index.html style.css script.js /usr/share/nginx/html/

# Tell Docker that the container listens on port 80
EXPOSE 80