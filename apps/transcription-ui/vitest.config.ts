import { defineConfig } from "vitest/config";
import path from "node:path";

export default defineConfig({
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  test: {
    environment: "jsdom",
    setupFiles: ["./vitest.setup.ts"],
    css: false,
    globals: true,
    coverage: {
      provider: "v8",
      reporter: ["text", "lcov"],
      lines: 100,
      functions: 100,
      branches: 100,
      statements: 100,
      include: ["src/**/*.{ts,tsx}"],
    },
  },
});
