$ErrorActionPreference='Continue'
$bl=(Get-ChildItem work/portable-blender/*/blender.exe).FullName
& $bl -b -t 3 --python-exit-code 1 -P work/build-bosun.py *> work/bosun-build.log
if($LASTEXITCODE){Get-Content work/bosun-build.log -Tail 22;exit 1}
& $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- work/polished-renders/quarantine_bosun/quarantine-bosun-authored.glb work/polished-renders/quarantine_bosun *> work/bosun-render.log
if($LASTEXITCODE){exit 1}
$env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe'
node work/GAME/tools/gallery/test-actor-runtime.mjs work/polished-renders/quarantine_bosun/quarantine-bosun-authored.glb wheel outputs/quarantine-bosun-wheel-pose.png | Tee-Object -FilePath work/bosun-webgl.txt
if($LASTEXITCODE){exit 1}
work/reconstruction-env/Scripts/python.exe work/check-creature-studio.py quarantine_bosun bosun-webgl.txt
exit $LASTEXITCODE

