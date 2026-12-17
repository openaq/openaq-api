# Security Policy

A vulnerability is a technical issue in the OpenAQ API that attackers could use to exploit the
API, its data or the infrastructure it runs on.

This policy covers vulnerabilities in the OpenAQ API source code in this repository. For
vulnerabilities in the OpenAQ website or other OpenAQ services, see the security policy at:
<https://openaq.org/security/>.

You will not be paid a reward for reporting a vulnerability (known as a "bug bounty").

## Reporting a Vulnerability

Do not open a public GitHub issue or pull request for a security vulnerability.

If you think you found a vulnerability, even if you are not sure, report it right away by email
to <security@openaq.org>. Be as thorough as possible, and include the affected endpoints or code,
the steps to reproduce the issue, and any example requests or code.

When investigating and reporting a vulnerability in the OpenAQ API, you must not:

- break the law
- access unnecessary or excessive amounts of data
- modify data
- use high-intensity invasive or destructive scanning tools to find vulnerabilities
- try a denial of service (DoS), for example by overwhelming api.openaq.org or another service on
  openaq.org with a high volume of requests
- try to get around rate limits or API key restrictions on the production service
- tell other people about the vulnerability until we have disclosed it
- social engineer, phish or physically attack our staff or infrastructure
- demand money to disclose a vulnerability

Where possible, reproduce issues against a local instance of the API (see
[DEVELOPMENT.md](DEVELOPMENT.md)) rather than the production service.
