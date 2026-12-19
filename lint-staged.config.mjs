// Paths are quoted because the checkout path may contain spaces.
// web/ has its own config: lint-staged runs it from web/ so plugins resolve.
const quote = (files) => files.map((file) => `"${file}"`).join(" ")

export default {
  "api/**/*.py": (files) => [
    `uv run --directory api ruff check --fix ${quote(files)}`,
    `uv run --directory api ruff format ${quote(files)}`,
  ],
}
