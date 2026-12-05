import { defineConfig, mergeConfig } from 'vitest/config';
import appConfig from './vite.config.js';

export default mergeConfig(appConfig, defineConfig({
  test: {
    environment: 'jsdom',
    include: ['tests/**/*.test.jsx'],
    restoreMocks: true,
    coverage: {
      provider: 'v8',
      include: ['src/App.jsx', 'src/TaskManager.jsx'],
      reportsDirectory: 'qa/evidence/coverage',
      reporter: [
        'text-summary',
        ['text', { file: 'summary.txt' }],
        'lcovonly',
      ],
    },
  },
}));
