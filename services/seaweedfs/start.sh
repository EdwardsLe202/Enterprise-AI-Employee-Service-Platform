#!/bin/sh
set -eu
umask 077
for secret in "$S3_ADMIN_SECRET" "$S3_SECRET_KEY"; do
  case "$secret" in *[!0-9a-fA-F]*|'') echo "Expected hexadecimal storage credentials" >&2; exit 1;; esac
  [ "$(printf %s "$secret" | wc -c)" -ge 32 ] || exit 1
done
[ "$S3_ADMIN_SECRET" != "$S3_SECRET_KEY" ] || exit 1
cat > /tmp/s3.json <<EOF
{
  "identities": [
    {"name":"bootstrap","credentials":[{"accessKey":"policy-admin","secretKey":"$S3_ADMIN_SECRET"}],"actions":["Admin"]},
    {"name":"portal","credentials":[{"accessKey":"policy-api","secretKey":"$S3_SECRET_KEY"}],"policyNames":["originals"]}
  ],
  "policies":[{"name":"originals","content":"{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":[\"s3:GetObject\",\"s3:PutObject\"],\"Resource\":\"arn:aws:s3:::$STORAGE_BUCKET/originals/*\"}]}"}]
}
EOF
unset S3_ADMIN_SECRET S3_SECRET_KEY
exec weed server -dir=/data -ip=127.0.0.1 -ip.bind=127.0.0.1 -volume.max=4 \
  -s3 -s3.ip.bind=0.0.0.0 -s3.config=/tmp/s3.json
