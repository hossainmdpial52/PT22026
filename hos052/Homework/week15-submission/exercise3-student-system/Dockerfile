# Use the official PHP image with Apache web server
FROM php:8.2-apache

# Install the mysqli extension so PHP can talk to MySQL
RUN docker-php-ext-install mysqli

# Copy our application files into the Apache web folder
COPY app/ /var/www/html/

# Apache listens on port 80 inside the container
EXPOSE 80