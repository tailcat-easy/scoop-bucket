# Easy Tailcat Scoop bucket

Install [Easy Tailcat](https://github.com/tailcat-easy/tailcat-easy) on Windows x64 or ARM64 with [Scoop](https://scoop.sh/).

```powershell
scoop bucket add tailcat-easy https://github.com/tailcat-easy/scoop-bucket
scoop install tailcat-easy/tailcat-easy
tailcat-easy version
```

Open **Easy Tailcat** from the Start menu. Use `scoop update tailcat-easy` to update or `scoop uninstall tailcat-easy` to remove.

GitHub Actions checks the latest stable release daily, verifies archive digests and tests installation on Windows. Maintainers can also run **Sync and test** manually.
