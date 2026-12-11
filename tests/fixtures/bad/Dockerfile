FROM golang:latest
ARG GITHUB_TOKEN
ENV API_KEY=abc LOG_LEVEL=info
WORKDIR /app
COPY . .
RUN apt-get update
RUN apt-get install -y curl
RUN apk add --no-install-recommends ca-certificates
RUN go mod download && go build -o /server .
RUN rm -rf /tmp/build
ADD https://example.com/tool.tar.gz /opt/
CMD ./server
