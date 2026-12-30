# `video_audit.py`

`video_audit.py` checks a video collection XML file against the video files
stored alongside it. It prints any issues it finds; it does not modify the XML
file or video files.

## Requirements

Use Python 3 and install the project dependencies from the scripting directory:

```sh
python -m pip install -r requirements.txt
```

## Usage

Run the command from the scripting directory:

```sh
python video_audit.py --video-file path/to/videos.xml
```

The required `-f` / `--video-file` option names a readable XML file. Quote the
path if it contains spaces. Use `python video_audit.py --help` to display the
command-line help.

The audit searches for video files recursively in the directory containing the
XML file. XML `<source>` paths should be relative to that directory.

## XML input

The XML must have a `<title>` and `<copyright>` element. Each `<video>`
entry needs a `<source>`and a `<caption>`; `<date>` and `<location>` may 
be omitted, but the audit reports them as missing. For example:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<collection>
  <title>Coastal Trip</title>
  <video>
    <source>Videos/coast.mov</source>
    <caption>Waves along the coast.</caption>
    <date>June, 2024</date>
    <location>California</location>
  </video>
</collection>
```

The root element name is not checked, but `<title>`, `<copyright>` and 
each `<video>` entry must be direct children of the root.

## Checks performed

The audit reports:

- Duplicate `<source>` entries.
- Recognized video files that have no XML entry.
- XML source entries with no corresponding video file.
- Missing or shorter-than-two-character captions.
- Missing dates and locations.
- Dates with an invalid ordinal indicator when the date includes a comma.
- The first video date that is out of chronological order in the XML.

Video files are recognized by the case-insensitive extensions `.mov`, `.avi`,
`.mp4`, and `.wmv`. Dates are sorted using `media_date_parser.py`. Supported
forms include a year (`2024`), month and year (`June, 2024`), month, ordinal
day, and year (`March 14th, 2024`), approximate dates (`Circa 2024`,
`Summer 2024`), and `Unknown`. The parser prints diagnostics for some invalid
month, day, or ordinal values. 

## Output and limitations

Findings are printed to standard output in separate sections. If there are no
findings, the command prints no success summary. Findings alone do not set a
failure exit status, so automation should not treat a zero exit status as proof
that the XML and video files are consistent. XML read or parse errors are
reported and terminate the command.
