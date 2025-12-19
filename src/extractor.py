import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any

import requests
from google.cloud import storage, bigquery

logging.basicConfig(level=logging.INFO)


def get_amazon_access_token(client_id: str, client_secret: str, refresh_token: str) -> str:
	"""
	Placeholder for Amazon Ads OAuth2 token exchange.
	Replace this with the actual token exchange flow you use (client credentials or refresh token).
	"""
	logging.info('Requesting Amazon Ads access token (placeholder)')
	# TODO: implement real OAuth2 flow
	return os.environ.get('AMAZON_ADS_ACCESS_TOKEN', '')


def fetch_ads_report(access_token: str, start_date: str, end_date: str) -> Dict[str, Any]:
	"""
	Fetch data from Amazon Ads API for the given date range.
	Returns JSON-serializable dictionary.
	"""
	logging.info('Fetching ads data for %s -> %s', start_date, end_date)
	# TODO: implement real requests to Amazon Ads endpoints
	# Example placeholder payload
	return {
		'start_date': start_date,
		'end_date': end_date,
		'rows': [],
	}


def save_json_to_gcs(bucket_name: str, object_name: str, data: Dict[str, Any]):
	client = storage.Client()
	bucket = client.bucket(bucket_name)
	blob = bucket.blob(object_name)
	blob.upload_from_string(json.dumps(data, default=str), content_type='application/json')
	logging.info('Saved data to gs://%s/%s', bucket_name, object_name)


def load_gcs_to_bigquery(dataset_id: str, table_id: str, gcs_uri: str):
	client = bigquery.Client()
	dataset_ref = client.dataset(dataset_id)
	table_ref = dataset_ref.table(table_id)

	job_config = bigquery.LoadJobConfig(
		source_format=bigquery.SourceFormat.NEWLINE_DELIMITED_JSON,
		write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
		autodetect=True,
	)

	load_job = client.load_table_from_uri(gcs_uri, table_ref, job_config=job_config)
	load_job.result()  # wait for completion
	logging.info('Loaded GCS data %s into %s.%s', gcs_uri, dataset_id, table_id)


def daterange_windows(total_days: int = 60, window_days: int = 30):
	"""Yield (start_date, end_date) tuples for windows ending today.
	Example: with total_days=60 and window_days=30 will yield two windows: last 30 days and previous 30 days.
	"""
	end = datetime.utcnow().date()
	windows = []
	for i in range(0, total_days, window_days):
		window_end = end - timedelta(days=i)
		window_start = window_end - timedelta(days=window_days - 1)
		windows.append((window_start.isoformat(), window_end.isoformat()))
	return windows


def main():
	# Configuration via environment variables
	bucket = os.environ.get('GCS_BUCKET') or 'your-gcs-bucket'
	bq_dataset = os.environ.get('BQ_DATASET') or 'your_dataset'
	bq_table = os.environ.get('BQ_TABLE') or 'your_table'

	client_id = os.environ.get('AMAZON_CLIENT_ID', '')
	client_secret = os.environ.get('AMAZON_CLIENT_SECRET', '')
	refresh_token = os.environ.get('AMAZON_REFRESH_TOKEN', '')

	access_token = get_amazon_access_token(client_id, client_secret, refresh_token)

	# Default: two windows of 30 days covering the last 60 days
	windows = daterange_windows(total_days=60, window_days=30)

	for start_date, end_date in windows:
		data = fetch_ads_report(access_token, start_date, end_date)
		object_name = f"amazon_ads/{start_date}_{end_date}.json"
		save_json_to_gcs(bucket, object_name, data)

		gcs_uri = f"gs://{bucket}/{object_name}"
		# Optionally load into BigQuery (requires dataset/table to exist and proper permissions)
		try:
			load_gcs_to_bigquery(bq_dataset, bq_table, gcs_uri)
		except Exception as e:
			logging.warning('BigQuery load failed: %s', e)


if __name__ == '__main__':
	main()

