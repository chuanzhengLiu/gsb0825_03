# syntax=docker/dockerfile:1

# ---- dev：Vite 开发服务器，供 docker-compose.dev.yml 使用（target: dev）----
FROM node:20-slim AS dev
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
CMD ["npm", "run", "dev"]

# ---- build：编译静态资源 ----
FROM node:20-slim AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# ---- prod（默认）：Nginx 托管静态文件并反向代理 /api，不再使用 dev server ----
FROM nginx:1.27-alpine AS prod
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
