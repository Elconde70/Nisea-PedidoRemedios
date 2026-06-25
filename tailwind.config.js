import flowbite from "flowbite/plugin";

export default {
  content: [
    "./app/templates/**/*.html",
    "./app/static/src/**/*.js",
    "./node_modules/flowbite/**/*.js"
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          red: "rgb(var(--color-brand-red) / <alpha-value>)",
          dark: "rgb(var(--color-brand-dark) / <alpha-value>)",
          muted: "rgb(var(--color-brand-muted) / <alpha-value>)"
        }
      },
      boxShadow: {
        soft: "0 10px 28px rgb(15 23 42 / 0.08)"
      }
    }
  },
  plugins: [flowbite]
};
