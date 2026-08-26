# ===== Stage 1: base =====
FROM node:20-slim AS base
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

# ===== Stage 2: development (vite dev server with HMR) =====
FROM base AS development
COPY . .
EXPOSE 5173
CMD ["npm", "run", "dev"]

# ===== Stage 3: build (produce static assets) =====
FROM base AS build
COPY . .
RUN npm run build

# ===== Stage 4: production (nginx serving static files + API proxy) =====
FROM nginx:1.27-alpine AS production
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
