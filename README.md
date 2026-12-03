# Mini ELK Stack Project: Search Application Logs

This educational Docker Compose project runs **Elasticsearch + Logstash + Kibana + Filebeat** and a small **Python HTTP application**. It requires **no Python packages**.

## Architecture

```text
Python app (writes newline-delimited JSON to /logs/events.jsonl)
     | shared Docker volume
     v
Filebeat (reads log file) -> Logstash (parses JSON, sets timestamp)
     -> Elasticsearch (daily demo-logs-* indexes) -> Kibana (Discover)
```

| Component | Role |
|---|---|
| Python app | Generates successful, failed, and slow HTTP request logs |
| Filebeat | Reads and forwards the application's JSON log lines |
| Logstash | Parses JSON, converts the event timestamp, adds a service name |
| Elasticsearch | Stores and searches events in `demo-logs-*` indexes |
| Kibana | Explores logs and creates visualizations |

## Requirements

- Docker Desktop (Windows, macOS, or Linux) with Docker Compose V2
- Allocate approximately **4–6 GB of RAM** to Docker; more may help startup
- Internet access the first time to download container images
- Host ports **8000**, **9200**, and **5601** available

The Elastic components all use the same version pinned in `.env`.

> **SECURITY NOTICE:** This project deliberately disables Elasticsearch authentication and TLS, and runs Filebeat as root for volume access. It binds published ports to `127.0.0.1`. **Use only on your own computer for local learning. Do not expose this deployment to a network or use it in production.**

## Start the project

Open PowerShell or a terminal **inside the `elk-stack-mini` folder** and run:

```bash
docker compose up -d
```

Check the status:

```bash
docker compose ps
```

Inspect startup logs if a component is still initializing:

```bash
docker compose logs --tail 50 elasticsearch logstash filebeat kibana
```

Open:
- Demo app: http://localhost:8000/ok
- Elasticsearch: http://localhost:9200/
- Kibana: http://localhost:5601/

The first startup can take a little time because images are large and Elasticsearch/Kibana initialize their services.

## Generate logs

No Python installation is required on your computer:

```bash
docker compose exec app python /app/generate_load.py
```

This makes **30 HTTP requests** to `/ok`, `/error`, `/slow`, and `/missing`.

You can also visit these addresses in your browser:

- http://localhost:8000/ok — HTTP 200
- http://localhost:8000/error — simulated HTTP 500
- http://localhost:8000/slow — HTTP 200 with simulated delay
- http://localhost:8000/missing — HTTP 404

## Explore the results in Kibana

1. Open http://localhost:5601/.
2. Go to **Stack Management → Data Views** (or find Data Views in Kibana search).
3. Create a data view named `demo-logs-*` with index pattern `demo-logs-*`.
4. Choose **`@timestamp`** as the timestamp field; save.
5. Open **Discover**, select `demo-logs-*`, and choose a time range including **Last 15 minutes** or **Last 1 hour**.
6. Try these **KQL** queries:

```text
app.status: 500
```

```text
app.level: "ERROR"
```

```text
service.name: "demo-web" and app.path: "/slow"
```

Useful columns: `@timestamp`, `app.level`, `app.path`, `app.status`, `app.duration_ms`, and `app.message`.

## Verify from Elasticsearch directly

Open the following link in a browser after generating requests:

http://localhost:9200/demo-logs-*/_count

It returns the total number of indexed events in `demo-logs-*`. The count may include the startup message and any repeated requests.

### Practice exercise

In Kibana Lens, create a line chart using `@timestamp` on the horizontal axis and **Count of records** on the vertical axis. Filter it to `app.status: 500`, then trigger more `/error` requests and observe the result.

## Stop or reset

Stop containers but **keep** stored Elasticsearch data and log files:

```bash
docker compose down
```

Completely reset the demonstration and **delete** its Docker volumes (including all indexed data and logs):

```bash
docker compose down -v
```

## Troubleshooting

- **No events in Kibana:** Run the load generator, verify Elasticsearch `/_count`, check the Kibana time picker, and check `docker compose logs filebeat logstash`.
- **Filebeat starts but no logs arrive:** This example reduces filestream's fingerprint threshold to 64 bytes so small demo files will be harvested. Ensure the demo app generated log lines.
- **Elasticsearch won't start:** Increase memory available to Docker, ensure port 9200 is unused, and inspect `docker compose logs elasticsearch`.
- **Kibana not loading:** Wait for Elasticsearch to report healthy, then inspect `docker compose logs kibana`.
- **Unexpected duplicates after reset:** Removing volumes with `docker compose down -v` removes Filebeat's tracking registry and Elasticsearch data together.

## Files

```text
elk-stack-mini/
├── .env
├── compose.yaml
├── README.md
├── app/
│   ├── server.py
│   └── generate_load.py
├── filebeat/
│   └── filebeat.yml
└── logstash/
    └── pipeline.conf
```

## Learn more

- https://www.elastic.co/docs/reference/beats/filebeat/filebeat-input-filestream
- https://www.elastic.co/docs/reference/beats/filebeat/logstash-output
- https://www.elastic.co/docs/deploy-manage/deploy/self-managed/install-elasticsearch-docker-compose
