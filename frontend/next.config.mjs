/** @type {import('next').NextConfig} */
const nextConfig = {
  // Standalone output is only needed for the Docker image; Netlify's Next.js
  // runtime manages its own build output.
  ...(process.env.NETLIFY ? {} : { output: "standalone" }),
};

export default nextConfig;
