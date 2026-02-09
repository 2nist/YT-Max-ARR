const { resolve } = require("path");

/** @type {import('@storybook/react-vite').StorybookConfig} */
module.exports = {
  stories: ["../renderer/src/**/*.stories.@(js|jsx|ts|tsx)"],
  addons: [
    "@storybook/addon-essentials",
    "@storybook/addon-interactions",
  ],
  framework: {
    name: "@storybook/react-vite",
    options: {},
  },
  docs: {
    autodocs: true,
  },
  viteFinal(config) {
    return {
      ...config,
      resolve: {
        ...config.resolve,
        alias: {
          ...(config.resolve?.alias || {}),
          "@shared": resolve(__dirname, "..", "Shared"),
        },
      },
      server: {
        ...(config.server || {}),
        fs: {
          allow: [resolve(__dirname, ".."), resolve(__dirname, "..", "renderer")],
        },
      },
    };
  },
};