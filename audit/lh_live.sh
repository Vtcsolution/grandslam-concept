cd "/e/Zia Data/GrandSlam-Concept/audit/data"
export CHROME_PATH="$(ls -d ~/AppData/Local/ms-playwright/chromium-*/chrome-win*/chrome.exe | tail -1)"
URL=${1:-https://grandslamvista.com/}; TAG=${2:-before}
for i in 1 2 3; do
  npx --yes lighthouse@12 "$URL" --quiet --chrome-flags="--headless=new" --output=json --output-path=./$TAG-mobile-$i.json >/dev/null 2>&1
  npx --yes lighthouse@12 "$URL" --quiet --preset=desktop --chrome-flags="--headless=new" --output=json --output-path=./$TAG-desktop-$i.json >/dev/null 2>&1
done
echo finished $TAG
