# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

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
