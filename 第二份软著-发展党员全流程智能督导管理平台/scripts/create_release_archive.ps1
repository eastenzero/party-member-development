param(
  [string]$OutputRoot = "release",
  [switch]$Zip
)

$ErrorActionPreference = "Stop"

$ProjectRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
$SoftwareName = "高校发展党员工作进度追踪与督办平台"
$Timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$ReleaseName = "$SoftwareName-软著归档-$Timestamp"
$ReleaseDir = Join-Path $ProjectRoot (Join-Path $OutputRoot $ReleaseName)
$MaterialsDir = Join-Path $ReleaseDir "$SoftwareName-软著材料"
$SourceDir = Join-Path $ReleaseDir "$SoftwareName-源代码"

function Copy-IfExists {
  param(
    [string]$Source,
    [string]$Destination
  )

  if (Test-Path $Source) {
    $Parent = Split-Path $Destination -Parent
    if (-not (Test-Path $Parent)) {
      New-Item -ItemType Directory -Path $Parent | Out-Null
    }
    Copy-Item -Path $Source -Destination $Destination -Recurse -Force
  }
}

if (Test-Path $ReleaseDir) {
  throw "Release directory already exists: $ReleaseDir"
}

New-Item -ItemType Directory -Path $MaterialsDir | Out-Null
New-Item -ItemType Directory -Path $SourceDir | Out-Null

Copy-IfExists -Source (Join-Path $ProjectRoot "materials\01_申请表信息") -Destination (Join-Path $MaterialsDir "01_申请表信息")
Copy-IfExists -Source (Join-Path $ProjectRoot "materials\02_使用说明书") -Destination (Join-Path $MaterialsDir "02_使用说明书")
Copy-IfExists -Source (Join-Path $ProjectRoot "materials\03_代码文档") -Destination (Join-Path $MaterialsDir "03_代码文档")
Copy-IfExists -Source (Join-Path $ProjectRoot "materials\04_界面截图") -Destination (Join-Path $MaterialsDir "04_界面截图")
Copy-IfExists -Source (Join-Path $ProjectRoot "materials\05_技术说明") -Destination (Join-Path $MaterialsDir "05_技术说明")
Copy-IfExists -Source (Join-Path $ProjectRoot "materials\06_最终归档") -Destination (Join-Path $MaterialsDir "06_最终归档")
Copy-IfExists -Source (Join-Path $ProjectRoot "materials\docx") -Destination (Join-Path $MaterialsDir "docx")
Copy-IfExists -Source (Join-Path $ProjectRoot "materials\P3_截图清单与说明书要点.md") -Destination (Join-Path $MaterialsDir "P3_截图清单与说明书要点.md")

Copy-IfExists -Source (Join-Path $ProjectRoot "src") -Destination (Join-Path $SourceDir "src")
Copy-IfExists -Source (Join-Path $ProjectRoot "backend") -Destination (Join-Path $SourceDir "backend")
Copy-IfExists -Source (Join-Path $ProjectRoot "scripts") -Destination (Join-Path $SourceDir "scripts")
Copy-IfExists -Source (Join-Path $ProjectRoot "README.md") -Destination (Join-Path $SourceDir "README.md")
Copy-IfExists -Source (Join-Path $ProjectRoot "DELIVERY.md") -Destination (Join-Path $SourceDir "DELIVERY.md")
Copy-IfExists -Source (Join-Path $ProjectRoot "package.json") -Destination (Join-Path $SourceDir "package.json")
Copy-IfExists -Source (Join-Path $ProjectRoot "package-lock.json") -Destination (Join-Path $SourceDir "package-lock.json")
Copy-IfExists -Source (Join-Path $ProjectRoot "requirements.txt") -Destination (Join-Path $SourceDir "requirements.txt")
Copy-IfExists -Source (Join-Path $ProjectRoot "index.html") -Destination (Join-Path $SourceDir "index.html")
Copy-IfExists -Source (Join-Path $ProjectRoot "vite.config.ts") -Destination (Join-Path $SourceDir "vite.config.ts")
Copy-IfExists -Source (Join-Path $ProjectRoot "tsconfig.json") -Destination (Join-Path $SourceDir "tsconfig.json")
Copy-IfExists -Source (Join-Path $ProjectRoot "tailwind.config.ts") -Destination (Join-Path $SourceDir "tailwind.config.ts")
Copy-IfExists -Source (Join-Path $ProjectRoot "postcss.config.js") -Destination (Join-Path $SourceDir "postcss.config.js")
Copy-IfExists -Source (Join-Path $ProjectRoot "components.json") -Destination (Join-Path $SourceDir "components.json")

$Manifest = @"
# $SoftwareName 软著归档包

生成时间：$Timestamp

## 目录说明

- `$SoftwareName-软著材料/`：申请表信息、使用说明书、代码说明、界面截图、技术说明、最终归档清单和项目规划 Word。
- `$SoftwareName-源代码/`：前端源码、后端源码、启动脚本、依赖配置和交付说明。

## 注意事项

1. 本归档包由 `scripts/create_release_archive.ps1` 生成。
2. 归档包不包含 `node_modules/`、`dist/`、`.venv/` 等可再生或本地环境目录。
3. 如需运行系统，请先在源代码目录安装前端和后端依赖。
4. 如需展示 Excel 导出，请启动后端服务。
"@

$Manifest | Set-Content -Path (Join-Path $ReleaseDir "README.md") -Encoding UTF8

if ($Zip) {
  $ZipPath = "$ReleaseDir.zip"
  Compress-Archive -Path (Join-Path $ReleaseDir "*") -DestinationPath $ZipPath -Force
  Write-Host "Release archive created: $ZipPath"
} else {
  Write-Host "Release directory created: $ReleaseDir"
}
