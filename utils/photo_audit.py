#! /usr/bin/env python3

import click
import os
from pathlib import Path

from media_date_parser import media_date_parser
from slideshow import SlideShow

        
@click.command(help="Audit the xml photo file and photo directory for missing entries.")
@click.option("-f", "--photo-file", 
              type=click.Path(exists=True, file_okay=True, dir_okay=False, readable=True),
              required=True,
              help="The xml photo information file"
)
@click.option("-d", "--photo-dir", 
              type=click.Path(exists=True, file_okay=False, dir_okay=True, readable=True),
              required=True,
              help="The photo directory path."
)
def photo_audit(photo_file, photo_dir):
    # We look for a number of issues in XML photo information files:
    #   1. Entries missing a corresponding image file
    #   2. Images files missing an entry in the photo information file
    #   3. An entry without a caption
    #   4. An entry with a caption missing proper ending punctuation
    #   5. An entry with an invalid date format
    #   6. An entry not in date order

    # Get a sorted list of photo files in the photo directory
    photo_files_set = set()
    for f in Path(photo_dir).iterdir():
        if f.is_file() and (f.suffix.lower() == '.jpg' or f.suffix.lower() == '.png'):
            photo_files_set.add(f.name)
        elif f.is_dir():
            for second_level_f in f.iterdir():
                if second_level_f.is_file and (second_level_f.suffix.lower() == ".jpg" or second_level_f.suffix.lower() == '.png'):
                    # Convert second level directory marker to a ":"
                    photo_files_set.add(f.name+":"+second_level_f.name)


    # Read all the photo information from the photo xml file
    slide_show = SlideShow()
    slide_show.from_xml_file(photo_file)
    photos_info_list = []
    for photo_info in slide_show.photos:
        # Convert second level directory marker to a ":"
        if os.sep in photo_info.image:
            photos_info_list.append(":".join(photo_info.image.split(os.sep)[1:]))
        else:
            photos_info_list.append(photo_info.image)

    # Look for duplicate entries    
    photos_info_set = set()
    dup_photos = set()
    for photo_info in photos_info_list:
        if photo_info in photos_info_set:
            dup_photos.add(photo_info)
        else:
            photos_info_set.add(photo_info)
    if len(dup_photos) > 0:
        print("\nDuplicate entries in xml file:")
        print("------------------------------")
        for photo_info in sorted(dup_photos):
            print(photo_info)

    # Look for entries missing and unknown entries in the xml file
    photo_files_not_in_xml_file = photo_files_set.difference(photos_info_set)
    if len(photo_files_not_in_xml_file) > 0:
        print("\nPhoto files missing an entry in the xml file:")
        print("---------------------------------------------")
        for photo_file in sorted(photo_files_not_in_xml_file):
            print(photo_file)

    # Look for entries in the xml file for no corresponding photo file        
    photo_in_xml_file_with_no_photo_file = photos_info_set.difference(photo_files_set)
    if len(photo_in_xml_file_with_no_photo_file) > 0:
        print("\nEntry in xml file with no corresponding photo file:")
        print("===================================================")
        for photo_entry in sorted(photo_in_xml_file_with_no_photo_file):
            print(photo_entry)

    # Check we have a caption
    missing_caption_set = set()
    for photo_info in slide_show.photos:
        if len(photo_info.caption) < 2:
            missing_caption_set.add(photo_info.image)
    if len(missing_caption_set) > 0:
        print("\nMissing caption for photo in photo file:")
        print("========================================")
        for photo_entry in missing_caption_set:
            print(photo_entry)

    # Verify the punctuation on captop
    bad_caption_punctuation_set = set()
    for photo_info in slide_show.photos:
        if photo_info.caption[-1] not in ['.', '?', '!', '"']:
            bad_caption_punctuation_set.add(photo_info.image)
    if len(bad_caption_punctuation_set) > 0:
        print("\nBad caption punctuation for photo in photo file:")
        print("================================================")
        for photo_entry in bad_caption_punctuation_set:
            print(photo_entry)

    # List out of date photos by parsing the date string. The parser
    # will also indicate photos with invalid date string formats including:
    #   1. Bad date ordinal
    #   2. Invalid month
    #   3. Invalid day in month
    dates = [photo_info.date for photo_info in slide_show.photos]
    real_dates = [photo_date for photo_date in dates if photo_date is not None]
    real_dates_sorted= sorted(real_dates, key=media_date_parser)

    # Determine if there is an entry not in date order
    real_dates_sorted_index = 0
    for photo_date in dates:
        if photo_date is not None:
            if photo_date != real_dates_sorted[real_dates_sorted_index]:
                print(f"Photo date out of order: {photo_date}")
                break
            else:
                real_dates_sorted_index += 1


if __name__ == '__main__':
    photo_audit()
