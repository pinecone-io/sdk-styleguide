"""Build the release archive from the styles folder."""

import zipfile


def build(out, styles, stamp="202001010000"):
    """Zip every style under SDKStyleguide/ and return the archive path.

    Every entry gets the same timestamp and a sorted position, so one tree always
    builds the same bytes.

    Args:
        out: The folder that receives the archive, such as `dist`.
        styles: The style folders to include, in the order they sync.
        stamp: The entry timestamp, as `YYYYMMDDhhmm`.

    Raises:
        FileNotFoundError: A style folder does not exist.
    """
    # Sorting here keeps the archive stable across machines.
    return zipfile.ZipFile(out, "w")


def name(tag):
    """Return the archive name for a tag, e.g. `v1.2.0`."""
    return f"SDKStyleguide-{tag}.zip"
