$bl=(Get-ChildItem work/portable-blender/*/blender.exe).FullName
& $bl -b -t 3 --python-exit-code 1 -P work/build-destination-procession.py *> work/destination-procession-build.log
if($LASTEXITCODE){Get-Content work/destination-procession-build.log -Tail 12;exit 1}
$target='work/polished-renders/destination_erased'
& $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- "$target/destination-erased-authored.glb" $target *> work/destination-procession-render.log
if($LASTEXITCODE){exit 1}
$env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe'
node work/GAME/tools/gallery/test-actor-runtime.mjs "$target/destination-erased-authored.glb" axle.01 outputs/destination-erased-procession-pose.png | Tee-Object -FilePath work/destination-erased-procession-webgl.txt
if($LASTEXITCODE){exit 1}
work/reconstruction-env/Scripts/python.exe work/check-creature-studio.py destination_erased destination-erased-procession-webgl.txt
if($LASTEXITCODE){exit 1}
work/reconstruction-env/Scripts/python.exe work/compare-destination-procession.py
exit $LASTEXITCODE
