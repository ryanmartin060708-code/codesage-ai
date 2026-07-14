FROM node:20-alpine

WORKDIR /app

COPY package.json ./

# Install packages
RUN npm install --legacy-peer-deps

COPY . .

# Set environment
ENV NEXT_TELEMETRY_DISABLED 1
ENV NODE_ENV production

# Build next application
RUN npm run build

EXPOSE 3000

CMD ["npm", "run", "start"]
