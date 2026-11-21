FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

# Allow slower/blocked archive.ubuntu.com to be replaced at build time:
#   docker build --build-arg APT_MIRROR=archive.ubuntu.com ...
ARG APT_MIRROR=mirrors.aliyun.com

RUN sed -i "s|archive.ubuntu.com|${APT_MIRROR}|g; s|security.ubuntu.com|${APT_MIRROR}|g" \
      /etc/apt/sources.list \
 && apt-get update && apt-get install -y --no-install-recommends \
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
