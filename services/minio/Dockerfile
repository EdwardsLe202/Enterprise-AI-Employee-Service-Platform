FROM golang:1.25-bookworm AS build
ENV CGO_ENABLED=0 GOBIN=/out
RUN --mount=type=cache,target=/go/pkg/mod --mount=type=cache,target=/root/.cache/go-build \
    go install -trimpath -ldflags="-s -w" github.com/minio/minio@v0.0.0-20260212201848-7aac2a2c5b7c
RUN --mount=type=cache,target=/go/pkg/mod --mount=type=cache,target=/root/.cache/go-build \
    go install -trimpath -ldflags="-s -w" github.com/minio/mc@v0.0.0-20251106162529-77f82e18b540

FROM busybox:1.37
COPY --from=build /out/ /usr/local/bin/
COPY init.sh policy.json /bootstrap/
CMD ["minio", "server", "/data"]
