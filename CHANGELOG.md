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
