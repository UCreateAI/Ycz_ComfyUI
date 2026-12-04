# 把 YczSaveImages 安装到 ComfyUI 的 custom_nodes 目录。
#
# 默认创建目录联接（junction），源码改动即时生效；
# 使用 -Copy 则复制一份（适合打包/发布环境）。
#
# 示例：
#   powershell -ExecutionPolicy Bypass -File .\install.ps1
#   powershell -ExecutionPolicy Bypass -File .\install.ps1 -Copy
#   powershell -ExecutionPolicy Bypass -File .\install.ps1 -ComfyUIDir "D:\ComfyUI"

param(
    [string]$ComfyUIDir = "F:\Programs\ComfyUI_windows_portable\ComfyUI",
    [switch]$Copy
)

$ErrorActionPreference = "Stop"

$source = $PSScriptRoot
$customNodes = Join-Path $ComfyUIDir "custom_nodes"
$target = Join-Path $customNodes "YczSaveImages"

if (-not (Test-Path $customNodes)) {
    throw "找不到 custom_nodes 目录：$customNodes"
}

if (Test-Path $target) {
    $item = Get-Item $target -Force
    if ($item.LinkType) {
        Write-Host "移除已有的链接：$target -> $($item.Target)"
        cmd /c rmdir "$target"
    }
    elseif ($Copy) {
        Write-Host "覆盖已有的安装目录：$target"
        Remove-Item -Recurse -Force $target
    }
    else {
        throw "目标已存在且不是链接：$target。请先删除，或使用 -Copy 覆盖。"
    }
}

if ($Copy) {
    New-Item -ItemType Directory -Path $target | Out-Null
    Copy-Item -Path (Join-Path $source "*") -Destination $target -Recurse -Force
    Write-Host "已复制到：$target"
}
else {
    New-Item -ItemType Junction -Path $target -Target $source | Out-Null
    Write-Host "已创建目录联接：$target -> $source"
}

Write-Host ""
Write-Host "安装完成。重启 ComfyUI 后，在节点菜单的 ycz/image 下找到 Save Images (Ycz 多格式)。"