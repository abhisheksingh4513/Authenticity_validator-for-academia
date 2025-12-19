#!/usr/bin/env bash
set -euo pipefail

FILE=${1:-samples/sample.png}

curl -X POST "http://localhost:8000/api/v1/certificates/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@${FILE}" \
  -F "metadata={\"organization_id\":null,\"uploader_user_id\":null}" | jq .
