param($Actor)
$bl=(Get-ChildItem work/portable-blender/*/blender.exe).FullName;$d="work/polished-renders/$Actor";$label=$Actor.Replace('_','-');$model="$d/$label-authored.glb";$joint=if($Actor -eq 'ridgecock'){'vane'}else{'halo'}
& $bl -b -t 3 --python-exit-code 1 -P work/test-ring-and-vane.py -- $Actor *> "work/$Actor-fixture-test.log"; if($LASTEXITCODE){Get-Content "work/$Actor-fixture-test.log" -Tail 12;exit 1}
& $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- $model $d *> "work/$Actor-fixture-render.log"; if($LASTEXITCODE){exit 1}
$env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe';node work/GAME/tools/gallery/test-actor-runtime.mjs $model $joint "outputs/$label-pose.png" | Tee-Object -FilePath "work/$Actor-webgl.txt";if($LASTEXITCODE){exit 1}
work/reconstruction-env/Scripts/python.exe work/check-expansion-sculpt.py $Actor; if($LASTEXITCODE){exit 1}
Copy-Item work/restore-ring-and-vane.py,"work/$Actor-fixture.py",work/test-ring-and-vane.py,work/finish-ring-and-vane.ps1,work/check-expansion-sculpt.py "$d/source"; exit 0
