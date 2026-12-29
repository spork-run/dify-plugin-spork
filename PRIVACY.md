# Privacy Policy — Spork Dify Plugin

**Effective Date:** December 29, 2026
**Operator:** Family Media LLC (`https://spork.run`, `support@spork.run`)

## Data Collection & Processing

The Spork Dify plugin does not collect, store, or log user data locally inside the plugin runtime. When you invoke a Spork tool in a Dify workflow or agent, the plugin transmits only the explicit parameters you supply (such as a webpage URL, HTML document, image URL, audio URL, or image prompt) together with your Spork API key over HTTPS to Spork's fixed API endpoint (`https://api.spork.run`).

## Third-Party Transmission & External Services

- **Destination:** All outbound requests go solely to `https://api.spork.run` operated by Family Media LLC.
- **No unrelated tracking:** The plugin does not transmit telemetry, analytics, or credentials to any other external service.

## Storage & Retention

- **Default outputs:** Generated artifacts (screenshots, PDFs, transformed images, generated images, transcripts) are stored briefly so signed download URLs work, and automatically expire and delete within 24 hours.
- **Zero-retention mode:** You can pass `store: false` where supported or avoid storing outputs in external buckets. Full platform privacy terms are published at [https://spork.run/legal/privacy](https://spork.run/legal/privacy).

## Credentials & Security

Your Spork API key is stored encrypted by Dify's provider credential vault and sent exclusively in the `Authorization: Bearer` header over TLS to `https://api.spork.run`. The plugin never writes API keys to logs or tool outputs.

## Contact

For privacy inquiries or data deletion requests, email `support@spork.run`.
