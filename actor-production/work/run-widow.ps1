$ErrorActionPreference='Continue'
$bl=(Get-ChildItem work/portable-blender/*/blender.exe).FullName
& $bl -b -t 3 --python-exit-code 1 -P work/build-widow.py *> work/widow-build.log
if($LASTEXITCODE){Get-Content work/widow-build.log -Tail 22;exit 1}
& $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- work/polished-renders/upstream_widow/upstream-widow-authored.glb work/polished-renders/upstream_widow *> work/widow-render.log
if($LASTEXITCODE){exit 1}
$env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe'
node work/GAME/tools/gallery/test-actor-runtime.mjs work/polished-renders/upstream_widow/upstream-widow-authored.glb veil.inner outputs/upstream-widow-veil-pose.png | Tee-Object -FilePath work/widow-webgl.txt
if($LASTEXITCODE){exit 1}
work/reconstruction-env/Scripts/python.exe work/check-creature-studio.py upstream_widow widow-webgl.txt
exit $LASTEXITCODE

