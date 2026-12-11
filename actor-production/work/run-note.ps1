$ErrorActionPreference='Continue'
$bl=(Get-ChildItem work/portable-blender/*/blender.exe).FullName
& $bl -b -t 3 --python-exit-code 1 -P work/build-note.py *> work/note-build.log
if($LASTEXITCODE){Get-Content work/note-build.log -Tail 22;exit 1}
& $bl -b -t 3 --python-exit-code 1 -P work/render-actor-studio.py -- work/polished-renders/breathless_note/breathless-note-authored.glb work/polished-renders/breathless_note *> work/note-render.log
if($LASTEXITCODE){exit 1}
$env:ACTOR_REVIEW_BROWSER='C:/Program Files/Google/Chrome/Application/chrome.exe'
node work/GAME/tools/gallery/test-actor-runtime.mjs work/polished-renders/breathless_note/breathless-note-authored.glb lip.R outputs/breathless-note-lip-pose.png | Tee-Object -FilePath work/note-webgl.txt
if($LASTEXITCODE){exit 1}
work/reconstruction-env/Scripts/python.exe work/check-creature-studio.py breathless_note note-webgl.txt
exit $LASTEXITCODE

