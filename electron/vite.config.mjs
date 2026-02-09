import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { resolve } from "path";

const root = resolve("./renderer");

export default defineConfig({
  root,
  base: "./",
  plugins: [react()],
  build: {
    outDir: resolve("./dist"),
    emptyOutDir: true,
    rollupOptions: {
      input: resolve(root, "index.html"),
    },
  },
  server: {
    port: 5173,
    fs: {
      allow: [resolve(".."), root],
    },
  },
  resolve: {
    alias: {
      "@shared": resolve("../Shared"),
      "@": resolve(root, "src"),
    },
  },
});
