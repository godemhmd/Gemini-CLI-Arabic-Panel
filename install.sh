#!/bin/bash
set -e
echo "جاري تحميل وتثبيت منصة Gemini CLI العربية المتكاملة..."
sudo apt-get install -y tmux python3 curl unzip >/dev/null 2>&1 || true
mkdir -p ~/.gemini && cp -n config/GEMINI.md ~/.gemini/GEMINI.md
curl -L https://github.com -o /tmp/gcli.zip
unzip -q -o /tmp/gcli.zip -d /tmp/ && rm -rf cli-core && mv /tmp/gemini-cli-main cli-core
cp -f arabic-ui/*.tsx cli-core/packages/cli/src/ui/components/ 2>/dev/null || true
rm -f cli-core/.npmrc
cd cli-core && npm install --no-audit --no-fund && npm run build --workspace=packages/cli && sudo npm link --workspace=packages/cli
echo "تم التثبيت بنجاح! شغّل المنصة عبر: ./launch.sh"
