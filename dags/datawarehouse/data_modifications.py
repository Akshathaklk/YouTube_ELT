import logging

logger = logging.getLogger(__name__)
table = "yt_api"

def insert_row(cur, conn,schema,row):
    try:
        if schema == 'staging':
            video_id = 'video_Id'
            insert_sql = f"""
            INSERT INTO {schema}.{table} (Video_id, Video_Title, Upload_Date, Duration, Video_Views, Likes_Count, Comments_Count)
            VALUES (%(video_Id)s, %(title)s, %(publishedAt)s, %(duration)s, %(viewCount)s, %(likeCount)s, %(commentCount)s)
            """
        else:
            video_id = 'video_id'
            insert_sql = f"""
            INSERT INTO {schema}.{table} (Video_id, Video_Title, Upload_Date, Duration, Video_Type, Video_Views, Likes_Count, Comments_Count)
            VALUES (%(video_id)s, %(video_title)s, %(upload_date)s, %(duration)s, %(video_type)s, %(video_views)s, %(likes_count)s, %(comments_count)s)
            """
        cur.execute(insert_sql, row)
        conn.commit()
        logger.info(f"Inserted row with video_id: {row[video_id]}")
    except Exception as e:
        logger.error(f"Error inserting row with video_id: {row[video_id]} - {e}")
        raise e
    
def update_row(cur, conn, schema, rows):
    try:
        #staging
        if schema == 'staging':
            video_id = 'video_Id'
            upload_date = 'publishedAt'
            video_title = 'title'
            video_views = 'viewCount'
            likes_count = 'likeCount'
            comments_count = 'commentCount'
        else:
            video_id = 'video_id'
            upload_date = 'upload_date'
            video_title = 'video_title'
            video_views = 'video_views'
            likes_count = 'likes_count'
            comments_count = 'comments_count'
        cur.execute(f"""
        UPDATE {schema}.{table}
        SET Video_Title = %({video_title})s,
            Video_Views = %({video_views})s,
            Likes_Count = %({likes_count})s,
            Comments_Count = %({comments_count})s
        WHERE Video_id = %({video_id})s AND Upload_Date = %({upload_date})s
        """, rows)
        conn.commit()
    except Exception as e:
        logger.error(f"Error updating row with video_id: {rows[video_id]} - {e}")
        raise e
    
def delete_row(cur, conn, schema, ids_to_delete):
    try:
        ids_to_delete = f"""({', '.join(f"'{video_id}'" for video_id in ids_to_delete)})"""

        cur.execute(f"""
        DELETE FROM {schema}.{table}
        WHERE Video_id IN {ids_to_delete}
        """, ids_to_delete)

        conn.commit()
        logger.info(f"Deleted rows with video_ids: {ids_to_delete}")
        
    except Exception as e:
        logger.error(f"Error deleting rows with video_ids: {ids_to_delete} - {e}")
        raise e