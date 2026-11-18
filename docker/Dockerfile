FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc libc6-dev binutils python3 time \
    zlib1g libzstd1 liblzma5 libstdc++6 \
 && rm -rf /var/lib/apt/lists/*

COPY docker/artifacts/llvm-bolt /usr/local/bin/llvm-bolt
COPY docker/artifacts/libbolt_rt_instr.a /usr/local/lib/libbolt_rt_instr.a
COPY docker/artifacts/libbolt_rt_hugify.a /usr/local/lib/libbolt_rt_hugify.a
COPY bench/false_sharing_data.c /work/bench/false_sharing_data.c
COPY docker/run.sh /work/run.sh

RUN chmod +x /usr/local/bin/llvm-bolt /work/run.sh

WORKDIR /work
ENTRYPOINT ["/work/run.sh"]
