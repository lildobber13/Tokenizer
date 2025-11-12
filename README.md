# Tokenizer

Tokenizer is a small utility that takes large reference documents
(style guides, policies, primers, etc.) and compresses them into
token-efficient versions that are easier for LLMs to consume as context.

## Features

- Load text from:
  - `.txt`
  - `.md`
  - `.pdf` (basic text extraction)
- Estimate token usage for common LLMs (approximate)
- Compress documents with:
  - `summarize` mode – keeps main ideas, trims redundancy
  - `rules` mode – extracts rules and guidelines (great for style guides)
- Outputs plain text that’s easy to upload as an LLM reference file

## Install

```bash
pip install -e .
