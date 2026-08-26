# ---- 构建阶段：产出静态资源 ----
FROM node:20-slim AS build

WORKDIR /app

# 先装依赖以利用层缓存；用 npm ci 保证与 lockfile 一致
COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN npm run build

# ---- 运行阶段：Nginx 托管静态文件 ----
FROM nginx:1.27-alpine

# 自定义配置：SPA 路由回退 + 反代 /api 到 backend
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
