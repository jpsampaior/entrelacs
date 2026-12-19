// Paths are quoted because the checkout path may contain spaces.
const quote = (files) => files.map((file) => `"${file}"`).join(" ")

export default {
  "web/**/*.{ts,tsx,js,mjs}": (files) => [
    `npm --prefix web exec -- eslint --fix --max-warnings 0 ${quote(files)}`,
    `npm --prefix web exec -- prettier --write ${quote(files)}`,
  ],
  "web/**/*.{json,css,md}": (files) =>
    `npm --prefix web exec -- prettier --write ${quote(files)}`,
  "api/**/*.py": (files) => [
    `uv run --directory api ruff check --fix ${quote(files)}`,
    `uv run --directory api ruff format ${quote(files)}`,
  ],
}
