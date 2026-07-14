/** @type {import('next').NextConfig} */
const basePath = process.env.BASE_PATH || '/Dataton-2025---Tortilla-con-sal';

const nextConfig = {
  output: 'export',
  images: {
    unoptimized: true,
  },
  trailingSlash: true,
  basePath: basePath,
  assetPrefix: basePath,
  env: {
    NEXT_PUBLIC_BASE_PATH: basePath,
  },
}

module.exports = nextConfig
