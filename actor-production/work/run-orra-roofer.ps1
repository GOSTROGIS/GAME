$bl=(Get-ChildItem work/portable-blender/*/blender.exe)[0].FullName
$dir='work/polished-renders/orra_rain_in_ribs'
$model="$dir/orra-rain-in-ribs-authored.glb"
& work/reconstruction-env/Scripts/python.exe work/shape-orra-roofer.py
if($LASTEXITCODE){exit $LASTEXITCODE}
& $bl -b -t 3 --python-exit-code 1 -P work/build-orra-roofer.py *> work/orra-build.log
if($LASTEXITCODE){Get-Content work/orra-build.log -Tail 10;exit $LASTEXITCODE}
& $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- $model $dir *> work/orra-render.log
if($LASTEXITCODE){exit $LASTEXITCODE}
$env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe'
node work/GAME/tools/gallery/test-actor-runtime.mjs $model forearm.L outputs/orra-rain-in-ribs-pose.png *> work/orra-webgl.txt
if($LASTEXITCODE){exit $LASTEXITCODE}
& work/reconstruction-env/Scripts/python.exe work/check-creature-studio.py orra_rain_in_ribs orra-webgl.txt cast
exit $LASTEXITCODE
