# Stage 1: Build frontend
FROM node:16-alpine AS frontend-builder
# Set working directory for frontend
WORKDIR /app/frontend
# Copy package files and install dependencies
COPY frontend/package*.json ./
RUN npm install
# Copy the rest of the frontend code
COPY frontend/ ./
# Build the frontend application
RUN npm run build

# Stage 2: Setup Backend and combine with Frontend
FROM python:3.8-slim
# Set working directory for the final application
WORKDIR /app

# Install Gunicorn, a production-ready web server for Python
RUN pip install gunicorn

# Copy backend dependency file
COPY backend/requirements.txt ./
# Install backend dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire backend application code
COPY backend/ ./

# Create directories for static files and templates
RUN mkdir -p /app/static /app/templates

# Copy the built frontend static assets from the frontend-builder stage
COPY --from=frontend-builder /app/frontend/dist /app/static/

# Move the main index.html to the templates directory so Flask can serve it
RUN mv /app/static/index.html /app/templates/

# Expose port 8080 for the application
EXPOSE 8080

# The command to run the application using Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "4", "app:app"] 