# Use a small official Python image
FROM python:3.11-slim

# Show Python output (logs) immediately in "docker logs"
ENV PYTHONUNBUFFERED=1

# Set the working folder inside the container
WORKDIR /app

# Install the required Python libraries first (this step is cached by Docker)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY train_model.py app.py ./

# Train the model while building the image, this creates model.pkl
RUN python train_model.py

# The Flask app listens on port 5000
EXPOSE 5000

# Start the Flask application
CMD ["python", "app.py"]