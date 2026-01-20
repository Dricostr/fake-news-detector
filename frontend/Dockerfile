# Stage 1: Build React app
FROM node:18-alpine as build

WORKDIR /app

# Copier package.json et package-lock.json
COPY package*.json ./
RUN npm install

# Copier le reste du code et build
COPY . .
RUN npm run build

# Stage 2: Serve build via Nginx
FROM nginx:alpine

# Copier la build React dans le dossier Nginx
COPY --from=build /app/dist /usr/share/nginx/html

# Exposer le port 80
EXPOSE 80

# Lancer Nginx en foreground
CMD ["nginx", "-g", "daemon off;"]
