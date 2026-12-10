FROM node:24-bookworm-slim
WORKDIR /repo/frontend
ENV NEXT_TELEMETRY_DISABLED=1
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
COPY contracts/ ../contracts/
RUN npm run build
USER node
EXPOSE 3000
CMD ["npm", "start"]
