param([string]$OutputDirectory)
$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$workspace = Split-Path -Parent (Split-Path -Parent $project)
$repo = Join-Path $workspace 'work/nakagawa-reference'
$tool = Join-Path $workspace 'work/msys64/ucrt64'
if (-not $OutputDirectory) { $OutputDirectory = Join-Path $project 'original/private/phase7-windows-build' }
if (Test-Path -LiteralPath $OutputDirectory) { throw 'O diretório de saída já existe; preserve-o antes de executar novamente.' }
foreach ($item in @($repo, (Join-Path $tool 'bin/gcc.exe'), (Join-Path $repo 'build/shrek-win4/link-objects.rsp'))) {
    if (-not (Test-Path -LiteralPath $item)) { throw "Pré-requisito ausente: $item" }
}
$revision = (& git -C $repo rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $revision -ne 'adba2471bb9963f24533b7422a5e9119bd4c7116') { throw 'Revisão Nakagawa inesperada.' }
New-Item -ItemType Directory -Path $OutputDirectory | Out-Null
$OutputDirectory = (Resolve-Path -LiteralPath $OutputDirectory).Path
$stage = Join-Path $OutputDirectory 'source'
New-Item -ItemType Directory -Force -Path (Join-Path $stage 'src/rt'), (Join-Path $stage 'tests/native') | Out-Null
Copy-Item -LiteralPath (Join-Path $repo 'src/rt/hle_audio_codec.c') -Destination (Join-Path $stage 'src/rt/hle_audio_codec.c')
Copy-Item -LiteralPath (Join-Path $repo 'tests/native/hle_thread_selftest.c') -Destination (Join-Path $stage 'tests/native/hle_thread_selftest.c')
& git -C $stage init -q
if ($LASTEXITCODE -ne 0) { throw 'Falha ao preparar a cópia isolada.' }
foreach ($name in @('atrac-live-refill-experimental.patch','atrac-add-stream-arity.patch')) {
    $patch = Join-Path $project "patches/$name"
    & git -C $stage apply --check $patch
    if ($LASTEXITCODE -ne 0) { throw "Patch incompatível: $name" }
    & git -C $stage apply $patch
    if ($LASTEXITCODE -ne 0) { throw "Falha ao aplicar patch: $name" }
}
$oldPath = $env:PATH
try {
    $env:PATH = "$(Join-Path $tool 'bin');$oldPath"
    $gcc = Join-Path $tool 'bin/gcc.exe'
    $obj = Join-Path $OutputDirectory 'hle_audio_codec.o'
    Push-Location $repo
    try {
        & $gcc -O0 -g -fno-strict-aliasing '-Isrc/rt' '-Isrc/core' '-Isrc/rt/atrac3p' "-I$tool/include" -DSR_SDL3VK -D_CRT_SECURE_NO_WARNINGS -DSR_FLIGHT_RECORDER_LINKED -DPERF_AOT_INSTRUCTIONS=0 -DSR_PUBLIC_SAFE -c (Join-Path $stage 'src/rt/hle_audio_codec.c') -o $obj
        if ($LASTEXITCODE -ne 0) { throw 'Falha ao compilar a unidade ATRAC.' }
        $rsp = [IO.File]::ReadAllText((Join-Path $repo 'build/shrek-win4/link-objects.rsp'))
        $needle = 'build/shrek-win4/hle_audio_codec.o'
        if (([regex]::Matches($rsp,[regex]::Escape($needle))).Count -ne 1) { throw 'Lista de objetos inesperada.' }
        $rsp = $rsp.Replace($needle, ('"' + $obj.Replace('\','/') + '"'))
        $rspPath = Join-Path $OutputDirectory 'link.rsp'
        [IO.File]::WriteAllText($rspPath,$rsp,[Text.UTF8Encoding]::new($false))
        $exe = Join-Path $OutputDirectory 'shrek.exe'; $map = Join-Path $OutputDirectory 'shrek.map'
        & $gcc -O0 -g "-L$tool/lib" '-Wl,--no-insert-timestamp' "-Wl,-Map,$map" -o $exe "@$rspPath" -lSDL3 -lvulkan-1 -lmfplat -lgdi32 -lole32 -lshell32 -luuid -lwinmm -lws2_32
        if ($LASTEXITCODE -ne 0) { throw 'Falha ao ligar o executável Windows.' }
        Write-Output "Build experimental: $exe"
    } finally { Pop-Location }
} finally { $env:PATH = $oldPath }
