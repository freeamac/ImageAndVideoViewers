#! /usr/bin/env python3

import click
from dataclasses import dataclass
import os
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

from media_date_parser import media_date_parser

VIDEO_FILES = ['.mov', '.avi', '.mp4', '.wmv']


@dataclass
class VideoInfo:
    def __init__(self, video_path, video_caption, video_date=None, video_location=None):
        self.video_path = video_path
        self.video_caption = video_caption
        self.video_date = video_date
        self.video_location = video_location


def retrieve_videos(collection_path):
    """ Read the collection information and return a list of videos. """
    videos= []
    try:
        with open(collection_path, 'r', encoding="utf-8") as fp:
            xml_content = fp.read()
            root = ET.fromstring(xml_content)
            collection_name = root.find('title').text
            for video in root.findall('video'):
                video_info = VideoInfo(
                        #video_path=collection_path / Path(video.find('source').text),
                        video_path=video.find('source').text,
                        video_caption=video.find('caption').text,
                        video_date=video.find('date').text if video.find('date') is not None else None,
                        video_location=video.find('location').text if video.find('location') is not None else None,
                    )

                videos.append(video_info)
    except Exception as e:
        print("Error", f"Failed to read collection: {e}")
        sys.exit(1)
    return videos

def find_video_files(video_dir):
    video_files_set = set()
    for f in Path(video_dir).iterdir():
        if f.is_file() and f.suffix.lower() in VIDEO_FILES:
            if video_dir != '.':
                video_files_set.add(os.path.join(video_dir, f.name))
            else:
                video_files_set.add(f.name)
        elif f.is_dir():
            if video_dir != '.':
                new_videos = find_video_files(os.path.join(video_dir, f.name))
                video_files_set |= new_videos
            else:
                new_videos = find_video_files(f.name)
                video_files_set |= new_videos
    return video_files_set

@click.command(help="Audit the xml video file for missing, duplicate or unknown entries.")
@click.option("-f", "--video-file", 
              type=click.Path(exists=True, file_okay=True, dir_okay=False, readable=True),
              required=True,
              help="The xml video information file"
)
def video_audit(video_file):
    # We look for a number of issues in XML video information files:
    #   1. Entries missing a corresponding video file
    #   2. Video files missing an entry in the video information file
    #   3. An entry without a caption
    #   4. An entry without a date
    #   5. An entry without a location
    #   6. An entry with an invalid date format
    #   7. An entry not in date order

    # Get all the videos
    videos = retrieve_videos(video_file)

    # Get lists of all the individual video information of the videos
    video_paths = [video.video_path for video in videos]
    captions = [video.video_caption for video in videos]
    dates = [video.video_date for video in videos]
    locations = [video.video_location for video in videos]

    # Get a sorted list of video files by recursively searching the directory
    # containing the xml information file
    os.chdir(Path(video_file).parent.resolve().__str__())
    video_files_set = find_video_files('.')

    # Look for duplicate entries    
    video_paths_set = set()
    dup_videos = set()
    for video_path in video_paths:
        if video_path in video_paths_set:
            dup_videos.add(video_path)
        else:
            video_paths_set.add(video_path)
    if len(dup_videos) > 0:
        print("\nDuplicate entries in xml file:")
        print("------------------------------")
        for video_path in sorted(dup_videos):
            print(video_path)

    # Look for entries missing and unknown entries in the xml file
    video_files_not_in_xml_file = video_files_set.difference(video_paths_set)
    if len(video_files_not_in_xml_file) > 0:
        print("\nVideo files missing an entry in the xml file:")
        print("---------------------------------------------")
        for video_file in sorted(video_files_not_in_xml_file):
            print(video_file)

    # Look for entries in the xml file for no corresponding photo file        
    video_in_xml_file_with_no_video_file = video_paths_set.difference(video_files_set)
    if len(video_in_xml_file_with_no_video_file) > 0:
        print("\nEntry in xml file with no corresponding video file:")
        print("===================================================")
        for video_entry in sorted(video_in_xml_file_with_no_video_file):
            print(video_entry)

    # Look for missing captions
    video_paths_set = set()
    for index, caption in enumerate(captions):
        if caption is None or len(caption) < 2:
            video_paths_set.add(video_paths[index])
    if len(video_paths_set) > 0:
        print("\nVideo files missing a caption in the xml file:")
        print("----------------------------------------------")
        for video_path in video_paths_set:
            print(video_path)

    # Look for missing dates 
    video_paths_set = set()
    for index, video_date in enumerate(dates):
        if video_date is None:
            video_paths_set.add(video_paths[index])
    if len(video_paths_set) > 0:
        print("\nVideo files missing a date in the xml file:")
        print("-------------------------------------------")
        for video_path in video_paths_set:
            print(video_path)

    # Look for missing locations
    video_paths_set = set()
    for index, location in enumerate(locations):
        if location is None:
            video_paths_set.add(video_paths[index])
    if len(video_paths_set) > 0:
        print("\nVideo files missing a location in the xml file:")
        print("-----------------------------------------------")
        for video_path in video_paths_set:
            print(video_path)

    # Verify the date ordinal indicator
    bad_date_ordinal_indicator_set = set()
    for index, video_date in enumerate(dates):
        if (video_date is not None) and (',' in video_date) and (video_date.split(',')[0][-2:] not in ['st', 'nd', 'rd', 'th']):
            bad_date_ordinal_indicator_set.add(video_paths[index])
    if len(bad_date_ordinal_indicator_set) > 0:
        print("\nBad date ordinal for video in the xml file:")
        print("============================================")
        for video_path in bad_date_ordinal_indicator_set:
            print(video_path)

    # List out of date photos by parsing the date string. The parser
    # will also indicate photos with invalid date string formats including:
    #   1. Bad date ordinal
    #   2. Invalid month
    #   3. Invalid day in month
    real_dates = [date for date in dates if date is not None]
    real_dates_sorted = sorted(real_dates, key=media_date_parser)  # Also checks valid date format via tracback

    # Determine if there is an entry not in date order
    real_dates_sorted_index = 0
    for video_date in dates:
        if video_date is not None:
            if video_date != real_dates_sorted[real_dates_sorted_index]:
                print(f"Video date out of order: {video_date}")
                break
            else:
                real_dates_sorted_index += 1

if __name__ == '__main__':
    video_audit()
