# build React app into static files
FROM node:14 as build-stage
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# serve static files with Nginx
FROM nginx:alpine
COPY --from=build-stage /app/build /usr/share/nginx/html
# configure Nginx to serve the React app correctly
RUN rm /etc/nginx/conf.d/default.conf
COPY nginx.conf /etc/nginx/conf.d
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]