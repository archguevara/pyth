# Roblox Iceberg Helper — Windows EXE builder

This project builds a Windows `.exe` online using GitHub Actions. You do not need Python installed on your laptop.

## Build steps

1. Sign in to GitHub or create a free account at https://github.com/.
2. Create a new **public** repository (for example `roblox-iceberg-helper`).
3. Upload all files and folders from this ZIP, including the `.github/workflows/build.yml` file.
   - Make sure `.github/workflows/build.yml` is in that exact folder path in the repository.
4. Open the repository's **Actions** tab.
5. Select **Build Roblox Iceberg Helper EXE**.
6. Click **Run workflow**, then click the green **Run workflow** button.
7. Wait for the workflow to finish successfully.
8. Open the completed workflow run and download the artifact named **RobloxIcebergHelper-Windows**.
9. Extract the downloaded ZIP. It contains `RobloxIcebergHelper.exe`.

## Controls

- F6: Start/stop
- F7: Exit

## Notes

- This is an experimental screen-recognition controller. Iceberg detection is heuristic and may need tuning.
- Windows SmartScreen or antivirus may warn about a newly built unsigned executable. Only run it if you trust the source and have reviewed the script.
- Keep Roblox in windowed or borderless mode. Focus Roblox before starting the helper.
- Move the mouse to the top-left corner to trigger the PyAutoGUI failsafe.
