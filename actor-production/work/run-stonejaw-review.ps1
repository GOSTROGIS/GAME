$bl=(Get-ChildItem work/portable-blender/*/blender.exe)[0].FullName
$folder='work/polished-renders/stonejaw_vixen'
$model="$folder/stonejaw-vixen-authored.glb"
& $bl -b -t 1 --python-exit-code 1 -P work/test-stonejaw-vixen.py -- stonejaw_vixen *> work/vixen-encounter.log
if($LASTEXITCODE){exit $LASTEXITCODE}
& $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- $model $folder *> work/stonejaw-render.log
if($LASTEXITCODE){exit $LASTEXITCODE}
$env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe'
node work/GAME/tools/gallery/test-actor-runtime.mjs $model jaw outputs/stonejaw-vixen-pose.png | Tee-Object -FilePath work/stonejaw-webgl.txt
if($LASTEXITCODE){exit $LASTEXITCODE}
work/reconstruction-env/Scripts/python.exe work/check-creature-studio.py stonejaw_vixen stonejaw-webgl.txt
exit $LASTEXITCODE
