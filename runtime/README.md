# Soma serving

The [runtime specification](model.json) pins the official Q8 weights, F16 multimodal projector and model revisions. `python runtime/fetch-model.py` verifies the weight hashes. The model and prompts are downloaded from [Amini's GGUF repository](https://huggingface.co/AminiTech/Soma-1X-lite-GGUF).

## Docker Model Runner

Docker documents support for packaging a GGUF with its projector through `--mmproj`. Amini's GGUF card also lists Docker Model Runner. These establish a documented route. An image request is needed to verify that an installed engine version can load this exact checkpoint and generate document blocks.

With a working Docker Engine and its Model Runner plugin:

```sh
docker model install-runner --backend llama.cpp --gpu none --host 127.0.0.1
docker model package --gguf .runtime/Soma-1X-lite-Q8_0.gguf \
  --mmproj .runtime/mmproj-Soma-1X-lite-F16.gguf --context-size 8192 hakili/soma:q8
docker model configure hakili/soma:q8 -- --reasoning off --image-min-tokens 64 --image-max-tokens 4096
python run.py results/dmr-smoke --runtime runtime/model.json --model hakili/soma:q8 \
  --endpoint http://127.0.0.1:12434/engines/llama.cpp/v1/chat/completions --sample S01_clean
python evaluate.py results/dmr-smoke
```

Record the actual runner build, hardware and engine flags in a copy of the runtime metadata for comparative runs. Inspect the raw response and compare transcription with the native baseline. On the initial Hakili machine, `docker model` was unavailable and the Docker socket absent. The command sequence is unexecuted here.

[Model packaging](https://docs.docker.com/reference/cli/docker/model/package/) · [Configuration](https://docs.docker.com/ai/model-runner/configuration/) · [REST API](https://docs.docker.com/ai/model-runner/api-reference/)

## Native and containerized llama.cpp

Download the [official b12910 CPU archive](https://github.com/ggml-org/llama.cpp/releases/download/b12910/llama-b12910-bin-ubuntu-x64.tar.gz), then extract its top-level directory into `.runtime/llama`:

```sh
mkdir -p .runtime/llama
tar -xzf llama-b12910-bin-ubuntu-x64.tar.gz -C .runtime/llama --strip-components=1
./runtime/serve-native.sh
```

The native launcher binds to localhost port 8097. Hakili used this pinned binary for the initial study. To run the same binary in a container on a host with Docker, use the commands below. This route requires the host's x86-64 Linux runtime archive and model files. Container execution remains unverified on the initial machine.

```sh
docker run --rm --platform linux/amd64 -p 127.0.0.1:8097:8097 \
  -v "$PWD/.runtime:/soma:ro" ubuntu:24.04 \
  /soma/llama/llama-server --model /soma/Soma-1X-lite-Q8_0.gguf \
  --mmproj /soma/mmproj-Soma-1X-lite-F16.gguf --alias soma-1x-lite \
  --host 0.0.0.0 --port 8097 --threads 6 --parallel 1 --n-gpu-layers 0 \
  --ctx-size 8192 --image-min-tokens 64 --image-max-tokens 4096 --jinja --reasoning off --cache-prompt
```
