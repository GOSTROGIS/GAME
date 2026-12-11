param([string]$Actor,[string]$Joint)
$bl=(Get-ChildItem work/portable-blender/*/blender.exe).FullName
$d="work/polished-renders/$Actor";$label=$Actor.Replace('_','-');$mesh="$d/$label-authored.glb"
& $bl -b -t 3 --python-exit-code 1 -P work/build-frontier-rigs.py -- $Actor *> "work/$Actor-build.log"
if($LASTEXITCODE){Get-Content "work/$Actor-build.log" -Tail 13;exit 1}
& $bl -b -t 3 --python-exit-code 1 -P work/test-frontier-gait.py -- $Actor *> "work/$Actor-gait.log"
if($LASTEXITCODE){Get-Content "work/$Actor-gait.log" -Tail 14;exit 1}
$receipt="work/actor-drafts/bestiary/$Actor/reconstruction.json"
if(!(Test-Path $receipt)){$receipt="work/prioritized-drafts/$Actor/reconstruction.json"}
$source=New-Item -ItemType Directory -Force "$d/source"
Copy-Item work/frontier-joint-maps.py,work/build-frontier-rigs.py,work/frontier-creature-fittings.py,work/test-frontier-gait.py,work/check-frontier-renders.py,work/render-actor-studio.py,work/reconstruct-frontier-art.py,work/bake-actor-concept.py,work/run-frontier-studio.ps1,$receipt -Destination $source.FullName
& $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- $mesh $d *> "work/$Actor-render.log"
if($LASTEXITCODE){exit 1}
$env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe'
node work/GAME/tools/gallery/test-actor-runtime.mjs $mesh $Joint "outputs/$label-pose.png" |Tee-Object -FilePath "work/$Actor-webgl.txt"
if($LASTEXITCODE){exit 1}
& work/reconstruction-env/Scripts/python.exe work/check-frontier-renders.py $Actor
exit $LASTEXITCODE


