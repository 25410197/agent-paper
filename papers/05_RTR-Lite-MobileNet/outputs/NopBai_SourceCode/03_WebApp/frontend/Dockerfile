FROM node:20-alpine

WORKDIR /app
COPY package.json ./
RUN npm install

COPY . .

# URL backend được "nướng" vào bundle lúc build (NEXT_PUBLIC_*)
ARG NEXT_PUBLIC_API_URL=http://localhost:8000
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL

RUN npm run build

EXPOSE 3000
CMD ["npm", "start"]
