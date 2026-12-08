
# ============================================
# OVIA FRONTEND - Dockerfile
# ============================================

# STAGE 1: Build React application
FROM node:22-alpine AS builder

WORKDIR /app

# Copy package files
COPY ovia-frontend/package*.json ./

# Install dependencies
RUN npm ci

# Copy frontend source code
COPY ovia-frontend/ ./

# Build production application
RUN npm run build

# STAGE 2: Serve application using Nginx
FROM nginx:alpine

# Remove default Nginx configuration
RUN rm /etc/nginx/conf.d/default.conf

# Copy custom Nginx configuration
COPY ovia-frontend/nginx.conf /etc/nginx/conf.d/default.conf

# Copy production build
COPY --from=builder /app/dist /usr/share/nginx/html

# Expose HTTP port
EXPOSE 80

# Start Nginx
CMD ["nginx", "-g", "daemon off;"]