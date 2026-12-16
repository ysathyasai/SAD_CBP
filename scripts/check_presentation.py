"""Check the design deck's PowerPoint package, without opening the slides."""

import argparse
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

DECK = "YieldGrid_CBP_Presentation.pptx"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG_R = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"
MAX_XML = 1024 * 1024
MAX_ARCHIVE = 32 * 1024 * 1024


class PresentationCheckError(ValueError):
    """An actionable diagnostic that does not include package data."""


def xml_part(archive, name):
    if archive.getinfo(name).file_size > MAX_XML:
        raise PresentationCheckError("package XML part exceeds size limit")
    data = archive.read(name)
    # Parse only selected package and slide entries. No DTDs or entities.
    data = data.decode("utf-8-sig")
    if "<!DOCTYPE" in data.upper() or "<!ENTITY" in data.upper():
        raise PresentationCheckError("unexpected XML declaration in package metadata")
    return ET.fromstring(data)


def count_slides(path):
    if path.is_symlink() or path.stat().st_size > MAX_ARCHIVE:
        raise PresentationCheckError("expected a local presentation package within the size limit")
    with ZipFile(path) as archive:
        entries = archive.infolist()
        names = {part.filename for part in entries}
        if len(entries) != len(names) or sum(p.file_size for p in entries) > MAX_ARCHIVE:
            raise PresentationCheckError("duplicate or oversized presentation entries")
        if any(name.lower().endswith("/vbaproject.bin") for name in names):
            raise PresentationCheckError("macro-enabled parts are not expected in this presentation")
        if not {"[Content_Types].xml", "_rels/.rels", "ppt/presentation.xml",
                "ppt/_rels/presentation.xml.rels"} <= names:
            raise PresentationCheckError("missing presentation package metadata")
        if archive.testzip() is not None:
            raise PresentationCheckError("presentation entry checksum failed")

        content_types = xml_part(archive, "[Content_Types].xml")
        package_links = xml_part(archive, "_rels/.rels")
        expected_type = any(n.get("PartName") == "/ppt/presentation.xml" and n.get("ContentType") == CONTENT_TYPE
                            for n in content_types.findall(f"{{{CT}}}Override"))
        expected_link = any(n.get("Type") == f"{R}/officeDocument" and n.get("Target") == "ppt/presentation.xml"
                            and n.get("TargetMode") != "External"
                            for n in package_links.findall(f"{{{PKG_R}}}Relationship"))
        if not expected_type or not expected_link:
            raise PresentationCheckError("package does not identify a PowerPoint presentation")

        presentation = xml_part(archive, "ppt/presentation.xml")
        rels = xml_part(archive, "ppt/_rels/presentation.xml.rels")
        slide_ids = [slide.get(f"{{{R}}}id") for slide in
                     presentation.findall(f"./{{{P}}}sldIdLst/{{{P}}}sldId")]
        slide_links = [link for link in rels.findall(f"{{{PKG_R}}}Relationship")
                       if link.get("Type") == f"{R}/slide"]
        links_by_id = {link.get("Id"): link for link in slide_links}
        if (not slide_ids or None in slide_ids or len(slide_ids) != len(set(slide_ids))
                or len(links_by_id) != len(slide_links) or set(slide_ids) != links_by_id.keys()):
            raise PresentationCheckError("missing or duplicate slide relationships")

        targets = set()
        for slide_id in slide_ids:
            link = links_by_id[slide_id]
            target = link.get("Target", "")
            if (link.get("TargetMode") == "External" or not re.fullmatch(r"slides/slide[1-9][0-9]*\.xml", target)
                    or "ppt/" + target not in names or target in targets):
                raise PresentationCheckError("invalid or missing internal slide part")
            try:
                slide = xml_part(archive, "ppt/" + target)
            except (ET.ParseError, UnicodeError) as exc:
                raise PresentationCheckError("referenced slide has invalid XML") from exc
            if slide.tag != f"{{{P}}}sld":
                raise PresentationCheckError("referenced slide has an unexpected XML root")
            targets.add(target)
        return len(targets)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path,
                        help="inspect a draft without replacing the checked-in deck")
    options = parser.parse_args(argv)
    path = options.path if options.path is not None else Path(__file__).resolve().parent.parent / DECK
    try:
        total = count_slides(path)
    except PresentationCheckError as exc:
        reason = str(exc)
    except FileNotFoundError:
        reason = "presentation file was not found"
    except BadZipFile:
        reason = "file is not a readable PowerPoint ZIP package"
    except ET.ParseError:
        reason = "package metadata is not well-formed XML"
    except (OSError, ValueError, RuntimeError):
        reason = "package metadata or an entry could not be read"
    else:
        print(f"Verified PowerPoint package with {total} referenced slides.")
        return 0
    # Only our own fixed messages are shown, never raw XML or exception details.
    print(f"Presentation package check failed: {reason}.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
