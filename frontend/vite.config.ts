import { defineConfig } from "vite";

export default defineConfig({
  build: { target: "es2022" },
  worker: { format: "es" },
  // The package looks for its .wasm file next to itself, bundling it for the dev server breaks that.
  optimizeDeps: { exclude: ["@sqlite.org/sqlite-wasm"] },
});
