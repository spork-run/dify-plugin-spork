# Spork Web & Media Tools for Dify

Give Dify workflows, chatflows, and agents 8 stateless web, document, image, and audio tools powered by [Spork](https://spork.run) (`https://api.spork.run`) from a single API key and credit wallet.

**Source repository:** [https://github.com/spork-run/dify-plugin-spork](https://github.com/spork-run/dify-plugin-spork)

## Included Tools

| Tool | Endpoint | Description | Base cost |
| :--- | :--- | :--- | :--- |
| **Screenshot Website** | `POST /v1/screenshot` | Capture desktop, tablet, or mobile PNG/WebP/JPEG screenshots of any URL or HTML | 1 credit ($0.005) |
| **URL to Markdown** | `POST /v1/markdown` | Convert JS-rendered webpages or public PDF/DOCX/XLSX/CSV links into LLM-ready Markdown | 1 credit ($0.005) |
| **URL to JSON** | `POST /v1/extract` | Extract structured JSON matching a JSON Schema from any public webpage | 1 credit ($0.005) |
| **HTML to PDF** | `POST /v1/pdf` | Render raw HTML/CSS or a live URL to a print-ready A4/Letter PDF in Chromium | 1 credit ($0.005) |
| **Remove Background** | `POST /v1/bg-remove` | Remove image backgrounds to transparent PNG/WebP or solid/image composites | 1 credit ($0.005) |
| **Transform Image** | `POST /v1/image` | Resize, compress, rotate, convert (PNG/JPEG/WebP/AVIF), or 2x AI upscale images | 1 credit ($0.005) |
| **Transcribe Audio** | `POST /v1/transcribe` | Transcribe or translate audio URLs (MP3/WAV/M4A/OGG/FLAC) with Whisper v3 Turbo | 1 credit / min |
| **Generate Image** | `POST /v1/image-generate` | Generate or edit images with FLUX.2 (`klein-4b`, `klein-9b`, `dev`) | from 2 credits |

Failed calls do not consume usage credits. New accounts start with 500 free trial credits.

## Setup & Credentials

1. Create a free Spork account and generate an API key at [https://spork.run/dashboard/keys](https://spork.run/dashboard/keys).
2. Install **Spork Web & Media Tools** from the Dify Marketplace.
3. Open **Plugins → Spork Web & Media Tools → Authorize** and paste your `SPORK_API_KEY` (`sk_live_...`).
4. Dify validates your key automatically against `GET https://api.spork.run/v1/balance`.

## Connection Requirements

- Outbound HTTPS access to `https://api.spork.run` (port 443).
- No local Chromium, Puppeteer, FFmpeg, or GPU dependencies are required inside your Dify runtime.

## Usage Example

In any Dify Workflow or Agent node:
1. Add the **URL to Markdown** tool and pass `url: "https://spork.run/pricing"` with `only_main_content: true`.
2. Pass the returned Markdown text into an LLM node to summarize pricing or feed a knowledge pipeline.
3. Use **HTML to PDF** or **Screenshot Website** to turn generated HTML reports into shareable signed PDF/PNG links.

## License

MIT — [Family Media LLC (Spork)](https://spork.run)
