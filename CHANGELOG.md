# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).



## [2026-12-11]

### Added
- Structured error responses for all HTTP errors: `status`, `error`, `message`, plus an `errors` list on 422s with 
  `parameter`, `code`, `message`, `received` and `examples` per item.
  - Redis response caching via a new `@cached` decorator:
  - `GET /v3/locations`
  - `GET /v3/locations/{locations_id}`
  - `GET /v3/locations/{locations_id}/latest`
  - `GET /v3/parameters/{parameters_id}/latest`

### Changed
- Validation messages rewritten to be human-readable.
- Query model validation now raises `RequestValidationError` instead of `HTTPException`.
- Internal pydantic `ValidationError`s now return 500 instead of 422, and are logged.

### Fixed
- `bbox` regex pattern fixed so trailing or leading characters are rejected.
- `coordinates` with the wrong number of parts or non-numeric values now return a 422 instead of a 500.


## [2026-12-04]

### Added
  - Additional logging for exceptions in db.py fetch

### Changed
  - Upgradede from Python 3.11 to Python 3.14
  - Switched deployment architecture from x86_64 to ARM64
  - Replaced the Docker-based dependency layer build with a cross-platform `pip` install of manylinux wheels.
  - Path ID parameters again use `int` with bounds (`ge=1`, `le=INT32_MAX`) instead of the `Int32` type.
  - Upgraded dependencies to FastAPI 0.165, Starlette 1.10, Pydantic 2.14, asyncpg 0.32, aws-cdk-lib 2.278 and pytest 9.2
  - Added `poetry-plugin-export` as a required Poetry plugin

### Fixed
  - Tests now use the correct `ParametersLatestPathQuery` class name
  - Fix typo in middleware `last_mark`, changing `last_make` to `last_mark`

## [2026-12-02]

### Added

 - `order_by` and `sort_order` options for `/parameters/{parameters_id}/latest` endpoint.
    provides options for `sensorsId` and `locationsId` for `order_by` and `DESC/asc` and `ASC/asc`
    options for `sort_order`.

### Changed

 - `/parameters/{parameters_id}/latest` results are now ordered by `sensorsId` field in ascending
 - Resources that take a primary key in as a path query are now bounded to the int32 range (0-2147483647),
   previously if a user passed an int out of this range the API returned an HTTP 500 due to SQL error,
   now an HTTP 422 is thrown.
 - Query parameters for resources are now bounded to the int32 range (0-2147483647) preventing HTTP 500
   from upstream SQL error. Out of range values now return 422.
