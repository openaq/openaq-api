# Contributing to the OpenAQ API

Thanks for your interest in contributing to the OpenAQ API.

This repository contains the source code for setting up and deploying the
[OpenAQ API](https://api.openaq.org). If you only want to query air quality data, you don't need
this repository. See the [API documentation](https://docs.openaq.org) instead.

## OpenAQ-wide guidelines

All contributions must follow the OpenAQ-wide guidelines:

- [Contribution Guide](https://github.com/openaq/.github/blob/main/CONTRIBUTING.md)
- [Community Code of Conduct](https://github.com/openaq/.github/blob/main/CODE_OF_CONDUCT.md)
- [LLM Policy](https://github.com/openaq/.github/blob/main/LLM_POLICY.md)

If this repository's guidelines differ from the OpenAQ contribution guidelines, this repository's
guidelines apply. The only exception is the Code of Conduct, which always applies in full.

## AI/LLM usage

The [AI_POLICY.md](AI_POLICY.md) file supplements the
[OpenAQ LLM Policy](https://github.com/openaq/.github/blob/main/LLM_POLICY.md).
Please read both before contributing.

## Is this the right repository?

This repository covers the OpenAQ API, which includes endpoints, query parameters, responses,
rate limiting and deployment. The OpenAQ platform is spread across several
repositories, and some issues may belong elsewhere:

- Data fetching (a source isn't updating, or data is missing upstream):
  - Join us on Slack to report: [https://join.slack.com/t/openaq/shared_invite/zt-3bv5rrhnp-rgrQbf6CavRSihhTW_swmA](https://join.slack.com/t/openaq/shared_invite/zt-3bv5rrhnp-rgrQbf6CavRSihhTW_swmA)
- Loading data into the database: [openaq-ingestor](https://github.com/openaq/openaq-ingestor)
- Database tables, views and functions: [openaq-db](https://github.com/openaq/openaq-db)

If you're not sure which repository fits, open an issue here and a maintainer will help route it.

## Issues and pull requests

1. **Start with an issue.** Every pull request <u>must</u> be linked to an existing issue. Search
   existing issues first to make sure the issue hasn't already been reported. If no existing issue
   describes the bug or feature, open a new one using the relevant
   [issue template](.github/ISSUE_TEMPLATE).
2. **Get assigned.** If you'd like to work on an issue, comment on it and wait for a maintainer to
   assign it to you. Don't open a pull request until you have been assigned.
3. **Open a pull request.** Fill out the pull request template and link the issue in the PR body
   (e.g. `Closes #123`).

Pull requests that aren't linked to an issue, or that come from someone not assigned to it, may be
closed without review.

## Security

If you find a security vulnerability, don't open a public issue. Follow the
[SECURITY.md](SECURITY.md) guide instead.
