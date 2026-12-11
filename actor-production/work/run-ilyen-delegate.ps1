$bl=(Get-ChildItem work/portable-blender/*/blender.exe).FullName
$dir='work/polished-renders/ilyen_doorborn_outer_age'
$file="$dir/ilyen-doorborn-outer-age-authored.glb"
& $bl -b -t 3 --python-exit-code 1 -P work/build-ilyen-delegate.py -- ilyen_doorborn_outer_age *> work/ilyen-delegate-build.log
if($LASTEXITCODE){Get-Content work/ilyen-delegate-build.log -Tail 15;exit 1}
& $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- $file $dir *> work/ilyen-delegate-render.log
if($LASTEXITCODE){exit 1}
$env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe'
node work/GAME/tools/gallery/test-actor-runtime.mjs $file rib.door outputs/ilyen-doorborn-outer-age-pose.png | Tee-Object -FilePath work/ilyen-delegate-webgl.txt
if($LASTEXITCODE){exit 1}
work/reconstruction-env/Scripts/python.exe work/check-creature-studio.py ilyen_doorborn_outer_age ilyen-delegate-webgl.txt cast
exit $LASTEXITCODE
