# Backend de CardioDetect (Node/Express/TS) — build multi-stage.
FROM node:20-slim AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY tsconfig.json ./
COPY src ./src
RUN npm run build

FROM node:20-slim AS runtime
WORKDIR /app
ENV NODE_ENV=production
COPY package*.json ./
RUN npm ci --omit=dev
COPY --from=build /app/dist ./dist
# Imagen del estudio de ejemplo sembrado en memoria (store/memory.ts). En local se
# sirve desde ai/samples, carpeta que este contexto de build no alcanza.
# docker-compose la sobreescribe montando ai/samples en /samples.
COPY samples ./samples
ENV SAMPLES_DIR=/app/samples
EXPOSE 4000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
  CMD node -e "fetch('http://localhost:4000/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
CMD ["node", "dist/server.js"]
