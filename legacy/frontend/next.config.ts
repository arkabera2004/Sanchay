import path from "node:path";
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Turbopack otherwise walks up looking for a lockfile and finds an
  // unrelated one outside this repo, which produces a startup warning.
  // Pin the root explicitly to this directory.
  turbopack: {
    root: path.join(__dirname),
  },
};

export default nextConfig;
