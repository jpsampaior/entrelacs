import type { NextConfig } from "next"

// Rewrites are resolved at build time, so the Docker image takes API_URL as a
// build argument; `next dev` falls back to the local API.
const apiUrl = process.env.API_URL ?? "http://localhost:8000"

const nextConfig: NextConfig = {
  output: "standalone",
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${apiUrl}/api/:path*` }]
  },
}

export default nextConfig
