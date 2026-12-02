#!/bin/bash
set -e
cd "$(dirname "$0")"
if command -v cloudflared >/dev/null 2>&1; then
    tunnel_binary="$(command -v cloudflared)"
elif [ -x "$HOME/Downloads/cloudflared" ]; then
    tunnel_binary="$HOME/Downloads/cloudflared"
else
    printf 'Install cloudflared from https://developers.cloudflare.com/tunnel/downloads/\n'
    exit 1
fi
printf 'Keep the API running in the first terminal. Share the new HTTPS URL printed below.\n'
exec "$tunnel_binary" tunnel --url http://127.0.0.1:8000
