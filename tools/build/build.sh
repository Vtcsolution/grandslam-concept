# builds the three 3D files into site/js
cd "$(dirname "$0")"
npx esbuild src/scene.js --bundle --format=esm --minify --target=es2020 '--external:./scene-core.js?v=3' --outfile=../../site/js/scene.js
npx esbuild src/core.js --bundle --format=esm --minify --target=es2020 --outfile=../../site/js/scene-core.js
npx esbuild src/worker.js --bundle --format=iife --minify --target=es2020 --outfile=../../site/js/scene-worker.js
