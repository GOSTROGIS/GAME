param([string[]]$Actors)
$bl=(Get-ChildItem work/portable-blender/*/blender.exe)[0].FullName
foreach($slug in $Actors){
    $name=$slug.Replace('_','-')
    $dir="work/polished-renders/$slug"
    $joint=@{cairn_hound='jaw';barrow_listener='pinna';flint_pelt='flint.3';graveheat_matron='lid.1';lichen_back='cap.3';antlered_cairn='satellite.1';warm_cairn_ram='fault.1'}[$slug]
    & $bl -b -t 2 --python-exit-code 1 -P work/build-cairn-sculptures.py -- $slug *> "work/$slug-sculpt.log"
    if($LASTEXITCODE){Get-Content "work/$slug-sculpt.log" -Tail 10;exit $LASTEXITCODE}
    & $bl -b -t 1 --python-exit-code 1 -P work/test-cairn-encounters.py -- $slug *> "work/$slug-assay.log"
    if($LASTEXITCODE){Get-Content "work/$slug-assay.log" -Tail 9;exit $LASTEXITCODE}
    $model="$dir/$name-authored.glb"
    & $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- $model $dir *> "work/$slug-studio.log"
    if($LASTEXITCODE){exit $LASTEXITCODE}
    $env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe'
    node work/GAME/tools/gallery/test-actor-runtime.mjs $model $joint "outputs/$name-pose.png" | Tee-Object -FilePath "work/$slug-coastweb.txt"
    if($LASTEXITCODE){exit $LASTEXITCODE}
    work/reconstruction-env/Scripts/python.exe work/check-creature-studio.py $slug "$slug-coastweb.txt"
    if($LASTEXITCODE){exit $LASTEXITCODE}
}
