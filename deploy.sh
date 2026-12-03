#!/bin/bash
# Deploy one app's website to Firebase Hosting from Google Cloud Shell.
# Usage: bash deploy.sh <app-folder> <firebase-project-id> [site-id]
#   site-id is optional; when given, the site is created first if it doesn't exist.
set -e
APP="$1"; PROJECT="$2"; SITE="$3"
[ -z "$APP" ] || [ -z "$PROJECT" ] && { echo "Usage: bash deploy.sh <app-folder> <project-id> [site-id]"; exit 1; }

rm -rf ~/apps ~/site-build
git clone -q https://github.com/Shah1122360/apps ~/apps
mkdir -p ~/site-build/public
cp -r ~/apps/"$APP"/* ~/site-build/public/
cp -r ~/apps/assets ~/site-build/public/assets
sed -i 's#\.\./assets/#assets/#' ~/site-build/public/*.html
# Browsers re-check every file (cheap with ETags), so updates show up right away.
HDR='"headers":[{"source":"**","headers":[{"key":"Cache-Control","value":"no-cache"}]}]'
cd ~/site-build

if [ -n "$SITE" ]; then
  firebase hosting:sites:create "$SITE" --project "$PROJECT" --non-interactive || echo "(site may already exist, continuing)"
  echo "{\"hosting\":{\"site\":\"$SITE\",\"public\":\"public\",\"cleanUrls\":true,$HDR}}" > firebase.json
else
  echo "{\"hosting\":{\"public\":\"public\",\"cleanUrls\":true,$HDR}}" > firebase.json
fi

firebase deploy --only hosting --project "$PROJECT" --non-interactive
