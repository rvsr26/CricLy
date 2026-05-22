FROM node:20-slim

WORKDIR /app

# Install dependencies first (for caching)
COPY package*.json ./
RUN npm install

# Copy the rest of the source code
COPY . .

# Expose port 3000 for the gateway
EXPOSE 3000

# Run Vite with host 0.0.0.0 and port 3000
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "3000"]
