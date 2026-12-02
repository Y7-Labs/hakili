#!/bin/sh
set -eu
exec "${LLAMA_SERVER:-.runtime/llama/llama-server}" \
  --model .runtime/Soma-1X-lite-Q8_0.gguf --mmproj .runtime/mmproj-Soma-1X-lite-F16.gguf \
  --alias soma-1x-lite --host 127.0.0.1 --port 8097 --threads 6 --parallel 1 \
  --n-gpu-layers 0 --ctx-size 8192 --image-min-tokens 64 --image-max-tokens 4096 \
  --jinja --reasoning off --cache-prompt
