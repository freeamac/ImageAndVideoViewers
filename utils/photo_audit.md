# `photo_audit.py`

`photo_audit.py` checks a slideshow XML file against a directory of photos. It
prints any issues it finds; it does not modify the XML file or photo directory.

## Requirements

Use Python 3 and install the project dependencies from the scripting directory:

```sh
python -m pip install -r requirements.txt
```

## Usage

Run the command from the scripting directory:

```sh
python photo_audit.py --photo-file path/to/slideshow.xml --photo-dir path/to/photos
```

Both options are required:

| Option | Meaning |
| --- | --- |
| `-f`, `--photo-file` | Readable XML photo information file |
| `-d`, `--photo-dir` | Readable directory containing the photos |

Quote paths that contain spaces. Use `python photo_audit.py --help` to display
the command-line help.

## XML input

The XML file is expected to use the slideshow structure described by
[`slideshow.dtd`](slideshow.dtd): a `<slideshow>` element with a `<title>`, an
optional `<copyright>`, and one or more `<picture>` entries. Each picture
contains `<image>`, `<caption>`, `<date>`, and `<location>` elements and optional
`<asa>`, `<roll_num>` and `<roll_max>` elements. For
example:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<slideshow>
  <title>Coastal Trip</title>
  <copyright>Copyright 2024</copyright>
  <picture>
    <image>IMG_0001.jpg</image>
    <caption>Waves along the coast.</caption>
    <date>June, 2024</date>
    <location>California</location>
  </picture>
</slideshow>
```

Image paths in the XML need to correspond to photo names found under the
specified photo directory. The audit scans files in that directory and files
one directory level below it. It recognizes `.jpg` and `.png` extensions,
case-insensitively. For comparison, an XML image path containing the platform's
directory separator is normalized by dropping its first path component and
joining the remaining components with `:`; follow the path convention used by
the existing slideshow data.

## Checks performed

The audit reports:

- Duplicate image entries in the XML.
- Recognized photo files that have no XML entry.
- XML image entries with no corresponding recognized photo file.
- Captions shorter than two characters.
- Captions whose final character is not `.`, `?`, `!`, or `"`.
- The first photo date that is out of chronological order in the XML.

Dates are sorted using `media_date_parser.py`. Supported forms include a year
(`2024`), month and year (`June, 2024`), month, ordinal day, and year
(`March 14th, 2024`), approximate dates (`Circa 2024`, `Summer 2024`), and
`Unknown`. The parser also prints diagnostics for some invalid month, day, or
ordinal values.

## Output and limitations

Findings are printed to standard output in separate sections. If there are no
findings, the command prints no success summary. Findings alone do not set a
failure exit status, so automation should not treat a zero exit status as proof
that the XML and photo directory are consistent.

Captions should not be empty: although the audit checks for short captions, the
punctuation check indexes the final character and an empty caption can cause an
error.
