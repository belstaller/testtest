import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Move the Next.js app root to our interfaces layer
  // so the App Router resolves from src/interfaces/web/app/
  experimental: {},

  // Proxy /api/* requests to the FastAPI backend during development.
  // In production, configure your reverse proxy (nginx, etc.) instead.
  async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: `${process.env.INTERNAL_API_URL ?? "http://localhost:8000"}/api/:path*`,
      },
    ];
  },

  // Security headers
  async headers() {
    return [
      {
        source: "/(.*)",
        headers: [
          { key: "X-Frame-Options", value: "DENY" },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
        ],
      },
    ];
  },
};

export default nextConfig;
