# AudioVault Desktop

AudioVault Desktop is a GTK application from Paradox for NixOS and Sona. It gives direct access to the AudioVault catalog for downloads and saves audio-description tracks and TV archives to a folder you choose.

## Open and use

Open **AudioVault** from the applications menu. The first catalog pages load when the window opens.

1. Use **Up** and **Down** in **Category** to choose All movies and TV shows, Movies, or TV shows.
2. Press **Tab** to reach **Search titles**. Type part of a title, or clear the box to browse the category.
3. Press **Tab** to reach **Catalog results**. Use **Up** and **Down** to choose an entry. Pressing **Down** on the last row loads the next pages from AudioVault.
4. Press **Enter** to choose a folder for the selected entry, then select **Download here**. The picker opens in Downloads the first time and remembers your last choice until the app closes. The app signs in automatically with the public account provided by Paradox. A dialog announces when the file is saved.

You can also Tab to **Load more results** to page through the list. **Shift+Tab** moves back through the controls. The app fetches results from AudioVault on launch and when you search or change categories. It also checks the loaded pages for changes every two minutes while open. AudioVault offers audio-only files and applies a daily download limit to the shared account.

## Install

- On Windows x64, run the setup EXE. It creates an AudioVault Start menu shortcut under **Programs Paradox** and adds an uninstall entry to Windows settings.
- On Linux, run `bash audiovault-desktop-1.1.0-linux.sh`. The script detects the distribution, uses Nix on NixOS, and offers to install GTK dependencies through the system package manager when needed. Open **AudioVault** from the application menu.
- Windows and Linux standalone installations default to `Programs Paradox/AudioVault Desktop` in your user profile.

## Build on NixOS or include in another repository

The NixOS source archive contains the derivation. With Nixpkgs available as
`<nixpkgs>`, run `nix-build default.nix` from the extracted directory.
The Linux installer handles the per-user launcher and installation folder
on NixOS. To include AudioVault in a declarative NixOS configuration, copy the
extracted directory into the configuration repository and add
`(pkgs.callPackage ./audiovault-desktop/package.nix { })` to
`environment.systemPackages`.

Visit [AudioVault account registration](https://direct.audiovault.net/register) if you need an account.
