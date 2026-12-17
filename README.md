# OpenAQ API
[![Slack Chat](https://img.shields.io/badge/Chat-Slack-ff69b4.svg "Join us. Anyone is welcome!")](https://join.slack.com/t/openaq/shared_invite/zt-yzqlgsva-v6McumTjy2BZnegIK9XCVw)

## Overview

This repository contains the source code for the [OpenAQ API](https://api.openaq.org), a publicly
accessible API for querying real-time and historical air quality measurements on the OpenAQ
platform.

> [!NOTE]
> This repository is for setting up and deploying the OpenAQ API. If you just want to query data
> from the OpenAQ platform, visit https://api.openaq.org or https://docs.openaq.org.

The API is a [FastAPI](https://fastapi.tiangolo.com/) application that runs on AWS Lambda using
[mangum](https://mangum.io/), and its dependencies are managed with
[Poetry](https://python-poetry.org/).

## Development

To set up a local database, run the API, run the tests or configure rate limiting, see
[DEVELOPMENT.md](DEVELOPMENT.md).

## Platform overview

The API is one part of the OpenAQ platform:

- [openaq-fetch](https://github.com/openaq/openaq-fetch) and
  [openaq-fetch-lcs](https://github.com/openaq/openaq-fetch-lcs) fetch new data and write it to
  [S3](https://openaq-fetches.s3.amazonaws.com/index.html).
- [openaq-ingestor](https://github.com/openaq/openaq-ingestor) loads that data into the database.
- [openaq-db](https://github.com/openaq/openaq-db) defines the database schema.
- This repository serves the data through the API.

## Contributing

There are many ways to contribute. See the [contributing guide](CONTRIBUTING.md) to get started.

## Security

To report a vulnerability, don't open a public issue. See [SECURITY.md](SECURITY.md).
