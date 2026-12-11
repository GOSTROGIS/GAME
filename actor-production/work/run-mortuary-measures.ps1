param([string]$Actor,[string]$Joint)
$bl=(Get-ChildItem work/portable-blender/*/blender.exe).FullName
$dir="work/polished-renders/$Actor";$file=$Actor.Replace('_','-');$model="$dir/$file-authored.glb"
& $bl -b -t 3 --python-exit-code 1 -P work/build-mortuary-measures.py -- $Actor *> "work/$Actor-build.log"
if($LASTEXITCODE){Get-Content "work/$Actor-build.log" -Tail 18;exit 1}
& $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- $model $dir *> "work/$Actor-render.log"
if($LASTEXITCODE){exit 1}
$env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe'
node work/GAME/tools/gallery/test-actor-runtime.mjs $model $Joint "outputs/$file-pose.png" | Tee-Object -FilePath "work/$Actor-webgl.txt"
if($LASTEXITCODE){exit 1}
work/reconstruction-env/Scripts/python.exe work/check-creature-studio.py $Actor "$Actor-webgl.txt"
exit $LASTEXITCODE





