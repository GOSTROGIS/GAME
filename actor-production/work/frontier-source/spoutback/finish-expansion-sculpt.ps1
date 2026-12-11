param([string]$Actor,[string]$Joint)
$bl=(Get-ChildItem work/portable-blender/*/blender.exe).FullName
$d="work/polished-renders/$Actor";$label=$Actor.Replace('_','-');$mesh="$d/$label-authored.glb"
& $bl -b -t 3 --python-exit-code 1 -P work/build-expansion-sculpt.py -- $Actor *> "work/$Actor-build.log"
if($LASTEXITCODE){Get-Content "work/$Actor-build.log" -Tail 13;exit 1}
& $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- $mesh $d *> "work/$Actor-render.log"
if($LASTEXITCODE){exit 1}
$env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe'
node work/GAME/tools/gallery/test-actor-runtime.mjs $mesh $Joint "outputs/$label-pose.png" |Tee-Object -FilePath "work/$Actor-webgl.txt"
if($LASTEXITCODE){exit 1}
& work/reconstruction-env/Scripts/python.exe work/check-expansion-sculpt.py $Actor
exit $LASTEXITCODE

