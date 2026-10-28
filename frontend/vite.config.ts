/// <reference types="vitest/config" />
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

const server = "http://127.0.0.1:5000";
// 화면(React)이 아닌 서버 주소만 넘긴다. /login · /privacy · /admin 은 화면이라 넘기지 않는다
const toServer = ["/api", "/static", "/login/google", "/callback", "/logout", "/demo", "/sw.js", "/subscribe", "/unsubscribe", "/.well-known"];

export default defineConfig(({ command }) => ({
  plugins: [react()],
  base: command === "build" ? "/static/app/" : "/",
  build: {
    outDir: "../static/app",
    emptyOutDir: true,
  },
  server: {
    proxy: Object.fromEntries(toServer.map((path) => [path, server])),
  },
  test: {
    environment: "jsdom",
  },
}));
