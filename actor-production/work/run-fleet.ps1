$ErrorActionPreference='Continue'
$bl=(Get-ChildItem work/portable-blender/*/blender.exe).FullName
& $bl -b -t 3 --python-exit-code 1 -P work/build-fleet.py *> work/fleet-build.log
if($LASTEXITCODE){Get-Content work/fleet-build.log -Tail 22;exit 1}
& $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- work/polished-renders/fleet_one_shadow/fleet-one-shadow-authored.glb work/polished-renders/fleet_one_shadow *> work/fleet-render.log
if($LASTEXITCODE){exit 1}
$env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe'
node work/GAME/tools/gallery/test-actor-runtime.mjs work/polished-renders/fleet_one_shadow/fleet-one-shadow-authored.glb keel.R outputs/fleet-one-shadow-keel-pose.png | Tee-Object -FilePath work/fleet-webgl.txt
if($LASTEXITCODE){exit 1}
work/reconstruction-env/Scripts/python.exe work/check-creature-studio.py fleet_one_shadow fleet-webgl.txt
exit $LASTEXITCODE

