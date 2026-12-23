"""Write winget manifests for a built installer.  make_winget.py VERSION INSTALLER.exe OUTDIR
Submitting them to github.com/microsoft/winget-pkgs is a separate, manual step."""
import hashlib, os, sys

ID = "Sandalu123.Akuru"
REPO = "https://github.com/Sandalu123/akuru"
SCHEMA = "1.6.0"

def manifests(version, sha):
    head = "PackageIdentifier: %s\nPackageVersion: %s\n" % (ID, version)
    tail = "ManifestVersion: %s\n" % SCHEMA
    return {
        ID + ".yaml": head + "DefaultLocale: en-US\nManifestType: version\n" + tail,
        ID + ".installer.yaml": head + (
            "InstallerType: inno\nScope: user\nInstallers:\n- Architecture: x64\n"
            "  InstallerUrl: %s/releases/download/v%s/Akuru-Setup-%s.exe\n  InstallerSha256: %s\n"
            "ManifestType: installer\n") % (REPO, version, version, sha) + tail,
        ID + ".locale.en-US.yaml": head + (
            "PackageLocale: en-US\nPublisher: Sandalu123\nPackageName: Akuru\nPackageUrl: %s\n"
            "License: Apache-2.0\nLicenseUrl: %s/blob/main/LICENSE\n"
            "ShortDescription: Type Sinhala anywhere in Windows, in Unicode or legacy FM fonts.\n"
            "Tags:\n- sinhala\n- keyboard\n- unicode\nManifestType: defaultLocale\n") % (REPO, REPO) + tail,
    }

if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    version, installer, out = sys.argv[1:]
    with open(installer, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest().upper()
    os.makedirs(out, exist_ok=True)
    for name, text in manifests(version, sha).items():
        with open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    print("winget manifests written to", out)
