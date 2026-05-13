from datawarehouse.data_utils import get_conn_cursor, close_conn_cursor, create_schema, create_table, get_video_ids
from datawarehouse.data_modifications import insert_row, update_row, delete_row 
from datawarehouse.data_loading import load_data
from datawarehouse.data_transformation import transform_data

import logging
from airflow.decorators import task

logger = logging.getLogger(__name__)
table = "yt_api"

@task
def staging_table():
    schema = 'staging'
    conn,cur = None,None

    try:
        conn, cur = get_conn_cursor()
        YT_data = load_data()
        create_schema(schema)
        create_table(schema)

        table_ids = get_video_ids(cur, schema)

        for row in YT_data:
            if len(table_ids) == 0 or row['video_Id'] not in table_ids:
                insert_row(cur, conn, schema, row)
            else:
                if row['video_Id'] in table_ids:
                    update_row(cur, conn, schema, row)
                
        ids_in_json = {row['video_Id'] for row in YT_data}

        ids_to_delete = set(table_ids) - ids_in_json

        if ids_to_delete:
            delete_row(cur, conn, schema, ids_to_delete)
        
        logger.info(f"Staging table '{schema}.{table}' updated successfully.")
    except Exception as e:
        logger.error(f"Error updating staging table '{schema}.{table}': {e}")
        raise e
    finally:
        if conn and cur:
            close_conn_cursor(conn, cur)

@task
def core_table():
    schema = 'core'
    conn,cur = None,None

    try:
        conn, cur = get_conn_cursor()
        create_schema(schema)
        create_table(schema)

        table_ids = get_video_ids(cur, schema)
        current_video_ids = set()

        data = cur.execute(f"SELECT * FROM staging.yt_api;")
        rows = cur.fetchall()

        logger.info(f"Row data: {rows}")

        for row in rows:
            logger.info(f"Processing row: {row}")

            current_video_ids.add(row['video_id'])

            logger.info(f"Current video IDs after processing row: {current_video_ids}")

            if len(table_ids) == 0:
                logger.info("Core table is empty. Inserting all rows from staging.")
                transformed_row = transform_data(row)
                logger.info(f"Inserting row into core table: {transformed_row}")
                insert_row(cur, conn, schema, transformed_row)
                logger.info(f"Inserted row with video_id: {transformed_row['video_id']}")

            else:
                transformed_row = transform_data(row)
                if transformed_row['video_id'] in table_ids:
                    update_row(cur, conn, schema, transformed_row)
                    logger.info(f"Updated row with video_id: {transformed_row}")
                else:
                    insert_row(cur, conn, schema, transformed_row)

        ids_to_delete = set(table_ids) - current_video_ids
        if ids_to_delete:
            delete_row(cur, conn, schema, ids_to_delete)

        logger.info(f"Core table '{schema}.{table}' updated successfully.")
    except Exception as e:
        logger.error(f"Error updating core table '{schema}.{table}': {e}")
        raise e
    finally:
        if conn and cur:
            close_conn_cursor(conn, cur)