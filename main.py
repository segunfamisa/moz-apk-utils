import argparse
import re
import sys
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Union


def read_file_in_zip(zip_file: Union[Path, BytesIO], file_in_zip: str) -> bytes:
    try:
        with zipfile.ZipFile(file=zip_file, mode="r") as apk_zip:
            try:
                file_bytes = apk_zip.read(file_in_zip)
            except KeyError:
                print(
                    "Error: {} not found in {}".format(file_in_zip, file_in_zip),
                    file=sys.stderr,
                )
                sys.exit(1)
    except zipfile.BadZipFile:
        print(f"Error: {zip_file} is not a valid zip file", file=sys.stderr)
        sys.exit(1)
    return file_bytes


def get_revision(apk: Path) -> str:
    if not apk.is_file():
        print(f"Error: {apk} does not exist or is not a file", file=sys.stderr)
        sys.exit(1)

    # open APK and read assets/omni.ja
    omni_file = read_file_in_zip(zip_file=apk, file_in_zip="assets/omni.ja")

    # open omni.ja and read app constants
    app_constants = read_file_in_zip(zip_file=BytesIO(omni_file), file_in_zip="modules/AppConstants.sys.mjs")

    # extract source revision url from app constants file
    try:
        text = app_constants.decode("utf-8")
    except UnicodeDecodeError:
        # Fall back to latin-1 as a last resort; adjust if needed
        text = app_constants.decode("latin-1")

    # Example line:
    #   SOURCE_REVISION_URL: "https://url.com",
    pattern = re.compile(
        r'SOURCE_REVISION_URL\s*:\s*"([^"]+)"',
        re.MULTILINE,
    )

    match = pattern.search(text)
    if not match:
        print(
            "Error: SOURCE_REVISION_URL not found in modules/AppConstants.sys.mjs. This could be a debug (or non-official build)",
            file=sys.stderr,
        )
        sys.exit(1)

    url = match.group(1)

    return url


SUBPARSER_GET_REVISION = "get-revision"


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(
        description='CLI utility to help with parsing and extracting information from a Firefox APK'
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    info_parser = subparsers.add_parser(name=SUBPARSER_GET_REVISION, description="Get revision url for an APK")
    info_parser.add_argument("apk", type=Path, help="Path to the APK")

    args = parser.parse_args(argv)
    if args.command == SUBPARSER_GET_REVISION:
        url = get_revision(apk=args.apk)
        print("revision url: {}".format(url))
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
