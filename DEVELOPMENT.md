# Development

This guide covers running, testing and deploying the OpenAQ API locally. For how to contribute,
see [CONTRIBUTING.md](CONTRIBUTING.md).

## Overview

The API is a [FastAPI](https://fastapi.tiangolo.com/) application. In production it runs on AWS
Lambda using [mangum](https://mangum.io/), but locally it runs as a standard FastAPI app with
uvicorn. Dependencies are managed with [Poetry](https://python-poetry.org/).

```shell
poetry install
```

## Database

The API needs a PostgreSQL database with the OpenAQ schema. Contributors don't have access to the
production database, so you'll need to run one locally.

The schema and setup instructions live in [openaq-db](https://github.com/openaq/openaq-db).
Follow that repository's guide to create a local database, then point your settings file at it
(see [Settings](#settings)).

A fresh database will have the schema but little or no data, so most endpoints will return empty
results until you load some.

## Settings

Settings are loaded from `.env` files. To keep several environments, add a suffix to each file,
for example `.env.local` and `.env.staging`. For local development, `.env.local` should point at
your local database:

```
DATABASE_READ_USER=database-read-user
DATABASE_WRITE_USER=database-write-user
DATABASE_READ_PASSWORD=database-read-password
DATABASE_WRITE_PASSWORD=database-write-password
DATABASE_DB=database-name
DATABASE_HOST=localhost
DATABASE_PORT=5432
LOG_LEVEL=info
```

Never commit `.env` files.

## Running locally

Run from the repository root using the default `.env` file:

```shell
poetry run uvicorn openaq_api.main:app --reload --lifespan on
```

To load a specific file, set `DOTENV` to its suffix (without the `.env.` prefix):

```shell
DOTENV=local poetry run uvicorn openaq_api.main:app --reload --lifespan on
```

Any setting can be overridden with inline declared variables, which is handy for debugging:

```shell
DOTENV=local LOG_LEVEL=debug poetry run uvicorn openaq_api.main:app --reload --lifespan on
```

## Deployment

Deployment uses the AWS Cloud Development Kit (CDK), requires AWS credentials and additional
environment variables, and is handled by maintainers.

```shell
AWS_PROFILE=optional-profile-name DOTENV=production cdk deploy openaq-api-production
```

### Connecting to production (maintainers only)

> [!NOTE]
> This requires AWS credentials and access to the production environment, which only maintainers
> have. Contributors should use a local database.

Use `AWS_PROFILE` to pick the right credentials:

```shell
AWS_PROFILE=optional-profile-name DOTENV=production poetry run uvicorn openaq_api.main:app --reload --lifespan on
```

## Testing

From the repository root:

```shell
DOTENV=local poetry run pytest tests/
```

## Rate limiting

In production, rate limiting happens in two places: AWS WAF and the application itself, via
[Starlette middleware](https://www.starlette.io/middleware/). The application limiter needs a
[Redis](https://redis.io/) cluster.

### Turning it off

For most local work you can skip Redis entirely by turning rate limiting off with the
`RATE_LIMITING` setting.

### Running Redis locally

To test rate limiting, start a local Redis cluster with Docker:

```shell
docker run -e "IP=0.0.0.0" -p 7000-7005:7000-7005 grokzen/redis-cluster:7.0.7
```

Then set `REDIS_HOST=localhost` and `REDIS_PORT=7000`.

On some macOS systems, port 7000 is taken by AirPlay. To free it, turn off
`System Settings -> General -> AirPlay Receiver`.

### Settings

* `RATE_LIMITING`: turn application rate limiting on or off
* `RATE_AMOUNT_KEY`: the number of requests allowed with a valid API key
* `RATE_TIME`: the window, in minutes

For example, `RATE_AMOUNT_KEY=5` and `RATE_TIME=1` allow 5 requests per minute. The application
limit should be less than or equal to the limit set in AWS WAF.
