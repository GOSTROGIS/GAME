$ErrorActionPreference='Continue'
$bl=(Get-ChildItem work/portable-blender/*/blender.exe).FullName
& $bl -b -t 3 --python-exit-code 1 -P work/build-gutter.py *> work/gutter-build.log
if($LASTEXITCODE){Get-Content work/gutter-build.log -Tail 22;exit 1}
& $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- work/polished-renders/gutter_double/gutter-double-authored.glb work/polished-renders/gutter_double *> work/gutter-render.log
if($LASTEXITCODE){exit 1}
$env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe'
node work/GAME/tools/gallery/test-actor-runtime.mjs work/polished-renders/gutter_double/gutter-double-authored.glb shoulder.L outputs/gutter-double-arm-pose.png | Tee-Object -FilePath work/gutter-webgl.txt
if($LASTEXITCODE){exit 1}
work/reconstruction-env/Scripts/python.exe work/check-creature-studio.py gutter_double gutter-webgl.txt
exit $LASTEXITCODE
