# HFK 훅 키트 설치 · 윈도우용 (맥은 install.sh). 다시 실행하면 업데이트된다
# 이 파일은 UTF-8(BOM 포함)으로 저장한다. BOM 이 없으면 윈도우 PowerShell 5.1 이 한글을 깨뜨린다.
# 정본: hfk-workspace scripts/hook_kit/ (배포본을 직접 고치지 말 것)
param(
  [string]$ProjectDir = (Get-Location).Path,
  [string]$Base = $(if ($env:HOOK_KIT_BASE) { $env:HOOK_KIT_BASE } else { 'https://thehfk.github.io/hfk-ai-bss/hook-kit' })
)
$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch {}
$Files = @('kit_common.py','last_message.py','text_archive.py','text_check.py','codex_check.py','worklog_common.py','post_action_log.py','kit_setup.py','rules.txt','codex-switch.txt')

$dir = (Resolve-Path $ProjectDir).Path.TrimEnd('\')
if ($dir -eq $HOME.TrimEnd('\') -or $dir -match '^[A-Za-z]:$') {
  Write-Host '홈 폴더가 아니라 작업하는 프로젝트 폴더 안에서 실행해 주세요.'
  Write-Host "예: cd $HOME\Documents\내프로젝트 후 다시 실행"
  exit 1
}
Set-Location $dir

# 실제로 돌아가는 파이썬 고르기
$py = $null
foreach ($cand in @(@('py','-3'), @('python'), @('python3'))) {
  try {
    $exe = $cand[0]; $rest = @($cand | Select-Object -Skip 1)
    & $exe @rest -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) { $py = $cand; break }
  } catch {}
}
if (-not $py) {
  Write-Host '파이썬 3.8 이상이 필요합니다. https://www.python.org/downloads/ 에서 설치하고,'
  Write-Host "설치 첫 화면에서 'Add python.exe to PATH' 에 체크한 뒤 PowerShell 을 새로 열어 다시 실행해 주세요."
  exit 1
}
$launcher = ($py -join ' ')
$pyExe = $py[0]; $pyArgs = @($py | Select-Object -Skip 1)

$tmp = Join-Path ([IO.Path]::GetTempPath()) ('hfk-hook-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $tmp | Out-Null
try {
  foreach ($f in $Files) { Invoke-WebRequest -UseBasicParsing "$Base/$f" -OutFile (Join-Path $tmp $f) }
  & $pyExe @pyArgs (Join-Path $tmp 'kit_setup.py') $tmp --launcher $launcher --abs-path
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
} finally {
  Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
}
Write-Host "설치 완료: $dir"
Write-Host 'VS Code를 완전히 끄고 다시 연 뒤, 이 폴더를 믿는지 묻는 창이 나오면 동의를 눌러 주세요.'
Write-Host '폴더를 다른 곳으로 옮기면 그 폴더에서 이 설치를 한 번 더 실행해 주세요.'
