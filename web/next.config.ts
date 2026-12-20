import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Every Sanchay screen reads live, request-time data (a run can change
  // it at any moment) - there's no cacheable shell for Cache Components
  // to prerender, so it's off rather than fought on every route.
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
