param([string]$Actor,[string]$Joint,[string]$Category="bestiary")
$bl=(Get-ChildItem work/portable-blender/*/blender.exe).FullName
$dir="work/polished-renders/$Actor";$file=$Actor.Replace('_','-');$model="$dir/$file-authored.glb"
if(Test-Path "work/$Actor-foundry.py"){& work/reconstruction-env/Scripts/python.exe work/bake-forged-armor.py $Actor;if($LASTEXITCODE){exit $LASTEXITCODE}}
$textureBake=@{
    undertow_harpooner="bake-undertow-current.py"
    teth_varo="bake-teth-tailoring.py"
    fog_loaner="bake-debtor-mist.py"
    wax_driver="bake-driver-weave.py"
    wheel_porter="bake-porter-grain.py"
    hollow_smelter="bake-breath-combustion.py"
    exhale_rag="bake-breath-combustion.py"
}[$Actor]
if($textureBake){
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    & work/reconstruction-env/Scripts/python.exe "work/$textureBake"
    if($LASTEXITCODE){exit $LASTEXITCODE}
}
& $bl -b -t 3 --python-exit-code 1 -P work/build-breath-garments.py -- $Actor *> "work/$Actor-build.log"
if($LASTEXITCODE){Get-Content "work/$Actor-build.log" -Tail 18;exit 1}
& $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- $model $dir *> "work/$Actor-render.log"
if($LASTEXITCODE){exit 1}
$env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe'
node work/GAME/tools/gallery/test-actor-runtime.mjs $model $Joint "outputs/$file-pose.png" | Tee-Object -FilePath "work/$Actor-webgl.txt"
if($LASTEXITCODE){exit 1}
work/reconstruction-env/Scripts/python.exe work/check-creature-studio.py $Actor "$Actor-webgl.txt" $Category
exit $LASTEXITCODE





