from datetime import timedelta, datetime
import logging
import re
logger = logging.getLogger(__name__)

# def parse_duration(duration_str):

#     duration_str = duration_str.replace("P", "").replace("T", "")
#     logger.info(f"Parsing duration string: {duration_str}")
#     components = ["D", "H", "M", "S"]
#     values = {"D": 0, "H": 0, "M": 0, "S": 0}

#     for component in components:
#         if component in duration_str:
#             value, duration_str = duration_str.split(component)[0]
#             values[component] = int(value)
            
#     total_duration = timedelta(
#         days=values["D"], hours=values["H"], minutes=values["M"], seconds=values["S"]
#     )    
#     logger.info(f"Total duration parsed: {total_duration}")
#     return total_duration
def parse_duration(duration_str):
    """Parse ISO 8601 duration format (PT7M38S, P1DT2H30M, etc.)"""
    logger.info(f"Parsing duration string: {duration_str}")
    
    pattern = r'P(?:(\d+)Y)?(?:(\d+)M)?(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:([\d.]+)S)?)?'
    match = re.match(pattern, duration_str.strip())
    
    if not match:
        raise ValueError(f"Invalid ISO 8601 duration format: {duration_str}")
    
    years, months, days, hours, minutes, seconds = match.groups()
    
    total_duration = timedelta(
        days=int(days or 0) + (int(years or 0) * 365) + (int(months or 0) * 30),
        hours=int(hours or 0),
        minutes=int(minutes or 0),
        seconds=float(seconds or 0)
    )
    
    logger.info(f"Total duration parsed: {total_duration}")
    return total_duration

def transform_data(row):
    # Handle both staging (JSON with 'duration') and core (DB with 'duration') formats
    # duration_key = 'duration' if 'duration' in row else 'Duration'
    logger.info(f"Display Duration: {row['duration']}")
    duration_td = parse_duration(row['duration'])
    logger.info(f"Parsed duration for video_id {row['video_id']}: {duration_td}")
    row['duration'] = (datetime.min + duration_td).time()

    row['video_type'] = 'Shorts' if duration_td.total_seconds() < 60 else 'Normal'

    # Rename keys to match core table column names (lowercase)
    key_mapping = {
        'title': 'video_title',
        'publishedat': 'upload_date',
        'viewcount': 'video_views',
        'likecount': 'likes_count',
        'commentcount': 'comments_count'
    }
    for old_key, new_key in key_mapping.items():
        if old_key in row:
            row[new_key] = row.pop(old_key)
    logger.info(f"Transformed row for video_id {row['video_id']}: {row}")
    return row