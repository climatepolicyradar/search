# Search Vespa

## Purpose

- used for us to test Vespa locally

## Quickstart

### Getting the data in locally

The feeders read the latest production exports from S3, so log into AWS with the
production profile first.

```bash
# get the docker container running
just up

# deploy the app
just deploy

# feed the production exports into Vespa
cd ../vespa-feeder
uv run python -m vespa_feeder.labels
uv run python -m vespa_feeder.documents
uv run python -m vespa_feeder.document_metadata
uv run python -m vespa_feeder.passages
```
