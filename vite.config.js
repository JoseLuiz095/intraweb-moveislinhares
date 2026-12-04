import { defineConfig } from 'vite';
// Desenvolvimento. Para testes de rede, prefira acessar o servidor Python na porta 8080.
export default defineConfig({ build: { rollupOptions: { output: { manualChunks: { 'vendor-react': ['react','react-dom'], 'vendor-motion': ['motion/react'] } } } }, server: { host: '0.0.0.0', proxy: { '/api': { target: 'http://127.0.0.1:8080', changeOrigin: false } } } });
