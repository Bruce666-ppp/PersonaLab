import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
export default defineConfig(({ mode }) => ({
  plugins: [react()],
  root: mode === "pages" ? "site" : ".",
  base: mode === "pages" ? "/PersonaLab/" : "/",
  server: { host: "127.0.0.1", proxy: { "/api": "http://127.0.0.1:8000" } },
  build: {
    outDir: mode === "pages" ? "../pages-dist" : "dist",
    emptyOutDir: true,
  },
}));
