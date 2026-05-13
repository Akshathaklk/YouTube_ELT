# from airflow.decorators import DAG, task
from airflow import DAG
import pendulum
from datetime import timedelta
from api.video_stats import get_playlistId, get_video_ids, extract_video_stats, save_to_json
from datawarehouse.dwh import staging_table, core_table
from dataquality.soda import yt_elt_data_quality
local_tz = pendulum.timezone("Europe/London")

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "start_date": pendulum.datetime(2026, 1, 1, tz=local_tz),
    "email_on_failure": False,
    "email_on_retry": False,
    "email": ["airflow@example.com"],
    "max_active_runs": 1,
    "dagrun_timeout": timedelta(minutes=60),
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}
#variables
staging_schema = 'staging'
core_schema = 'core'

with DAG(
    dag_id="produce_json",
    default_args=default_args,
    description="A DAG to extract video stats and save to JSON",
    schedule="0 14 * * *",
    catchup=False,
    tags=["youtube", "json"],
) as dag:

    playlistId = get_playlistId()
    video_ids = get_video_ids(playlistId)
    video_stats = extract_video_stats(video_ids)
    save_to_json_task = save_to_json(video_stats)

    #Dependencies
    playlistId >> video_ids >> video_stats >> save_to_json_task

with DAG(
    dag_id="update_id",
    default_args=default_args,
    description="A DAG to process JSON data and update the staging table and core schema",
    schedule="0 14 * * *",
    catchup=False,
    tags=["youtube", "json"],
) as dag:

    update_staging = staging_table()
    update_core = core_table()

    #Dependencies
    update_staging >> update_core

with DAG(
    dag_id="data_quality",
    default_args=default_args,
    description="A DAG to run data quality checks using Soda Core",
    schedule="0 16 * * *",
    catchup=False,
    tags=["youtube", "json"],
) as dag_quality:

    soda_validate_staging = yt_elt_data_quality(staging_schema)
    soda_validate_core = yt_elt_data_quality(core_schema)

    #Dependencies
    soda_validate_staging >> soda_validate_core