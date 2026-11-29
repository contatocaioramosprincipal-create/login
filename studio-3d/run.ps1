param([string]$Blender="",[string]$Hdri="",[switch]$Render)
$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
node ./build.mjs
if($LASTEXITCODE -ne 0){throw "Falha na geração GLB"}
if($Render){
  if(!$Blender){$cmd=Get-Command blender -ErrorAction SilentlyContinue;if($cmd){$Blender=$cmd.Source}}
  if(!$Blender){$root=Join-Path $env:ProgramFiles "Blender Foundation";if(Test-Path $root){$Blender=(Get-ChildItem $root -Filter blender.exe -Recurse -File | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName}}
  if(!$Blender -or !(Test-Path $Blender)){throw "Blender não localizado. Informe -Blender caminho completo."}
  $args=@("--background","--factory-startup","--python-exit-code","1","--python","$PSScriptRoot\render.py","--","--input","$PSScriptRoot\axis-signature.glb","--out","$PSScriptRoot\output")
  if($Hdri){$args+=@("--hdri",$Hdri)}
  & $Blender @args
  if($LASTEXITCODE -ne 0){throw "Falha Blender"}
  if(!(Test-Path "$PSScriptRoot\output\manifest.json")){throw "Manifesto não encontrado"}
}
Write-Host "AXIS 3D Studio: etapa concluída."
