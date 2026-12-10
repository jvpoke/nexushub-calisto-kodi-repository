#!/usr/bin/env python3
"""Build a Kodi repository index and repository-addon package."""
from __future__ import annotations
import hashlib
import re
import shutil
import sys
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ADDON_ID = "plugin.program.nexushub.calisto"
REPO_ID = "repository.nexushub.calisto"
ADDONS_DIR = ROOT / "addons"
ADDON_DIR = ADDONS_DIR / ADDON_ID
REPO_DIR = ADDONS_DIR / REPO_ID


def read_addon_xml(zip_path: Path) -> bytes:
    with zipfile.ZipFile(zip_path) as zf:
        names = [n for n in zf.namelist() if n.endswith("/addon.xml") or n == "addon.xml"]
        if len(names) != 1:
            raise SystemExit(f"{zip_path}: esperado um único addon.xml")
        data = zf.read(names[0])
    root = ET.fromstring(data)
    if root.attrib.get("id") != ADDON_ID:
        raise SystemExit(f"ID inesperado: {root.attrib.get('id')!r}")
    if not root.attrib.get("version"):
        raise SystemExit("addon.xml sem versão")
    return data


def version_from_zip(path: Path) -> str:
    data = read_addon_xml(path)
    root = ET.fromstring(data)
    return root.attrib["version"]


def main() -> None:
    source = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
    if source:
        if not source.is_file() or source.suffix.lower() != ".zip":
            raise SystemExit("informe um arquivo ZIP válido")
        version = version_from_zip(source)
        target = ADDON_DIR / f"{ADDON_ID}-{version}.zip"
        for old in ADDON_DIR.glob(f"{ADDON_ID}-*.zip"):
            old.unlink()
        shutil.copy2(source, target)
    else:
        candidates = sorted(ADDON_DIR.glob(f"{ADDON_ID}-*.zip"))
        if not candidates:
            raise SystemExit("nenhum ZIP do addon encontrado")
        target = candidates[-1]
        version = version_from_zip(target)

    # Validate the version embedded in the filename as a useful typo check.
    if not re.fullmatch(re.escape(ADDON_ID) + r"-[^/]+\.zip", target.name):
        raise SystemExit("nome de pacote inválido")

    # Build the repository metadata from addon.xml inside the package.
    addon_xml = read_addon_xml(target).decode("utf-8")
    info = ET.fromstring(addon_xml)
    root = ET.Element("addons")
    root.append(info)
    ET.indent(root, space="    ")
    xml_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    (ROOT / "addons.xml").write_bytes(xml_bytes + b"\n")
    digest = hashlib.md5((ROOT / "addons.xml").read_bytes()).hexdigest()
    (ROOT / "addons.xml.md5").write_text(digest, encoding="ascii")

    # Package the repository addon for initial installation.
    repo_zip = REPO_DIR / f"{REPO_ID}-1.0.1.zip"
    if repo_zip.exists():
        repo_zip.unlink()
    with zipfile.ZipFile(repo_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in REPO_DIR.iterdir():
            if path.name == repo_zip.name or path.is_dir():
                continue
            zf.write(path, f"{REPO_ID}/{path.name}")
    print(f"Gerado: {target.relative_to(ROOT)}")
    print(f"Gerado: addons.xml (MD5 {digest})")
    print(f"Gerado: {repo_zip.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
