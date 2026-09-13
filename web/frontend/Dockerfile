# Frontend de CardioDetect (React/Vite) — build estático servido por nginx.
FROM node:20-slim AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:1.27-alpine AS runtime
COPY --from=build /app/dist /usr/share/nginx/html
# La imagen oficial pasa /etc/nginx/templates/*.template por envsubst al arrancar.
# BACKEND_URL: http://backend:4000 en docker-compose (default) o https://<fqdn> en Azure.
COPY nginx.conf.template /etc/nginx/templates/default.conf.template
ENV BACKEND_URL=http://backend:4000
EXPOSE 80
