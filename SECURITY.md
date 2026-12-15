# Security policy

## Reporting a vulnerability

Please do not report security problems through public issues, pull requests or discussions.

Use GitHub's private reporting instead: open the **Security** tab of this repository and choose
**Report a vulnerability**. Please include:

- a description of the problem and its impact,
- steps to reproduce it (a small configuration file and code snippet is ideal),
- the versions of `diskcache_configurable`, `diskcache` and `application-settings` you used,
- how you would like to be credited, if at all.

## What you can expect

This project is maintained by a small team, so the times below are targets, not guarantees.

- We acknowledge your report within 2 weeks.
- We keep you informed while we investigate and fix the problem.
- We aim to release a fix for a confirmed problem within 90 days.
- We coordinate disclosure with you. When the fix is released we publish a GitHub security advisory and credit you,
  unless you prefer not to be named. Please keep the problem confidential until then.
- We do not offer a bug bounty.

We will not take action against anyone who researches and reports a problem in good faith.

## Supported versions

Only the latest release receives security fixes. Fixes are not backported to older releases, so please upgrade.

## Scope

In scope are problems in the code of this package, for example:

- a configuration value that ends up in another setting than the one it is meant for, such as in an SQL statement,
- a configuration that silently drops or changes a setting.

Out of scope:

- Problems in [`diskcache`](https://github.com/grantjenks/python-diskcache),
  [`application-settings`](https://github.com/StockwatchDev/application_settings) or other dependencies. Please report
  those to their maintainers.
- Code execution through a cache folder that others can write to. `diskcache` reads cached values with `pickle`
  ([CVE-2025-69872](https://nvd.nist.gov/vuln/detail/CVE-2025-69872)), also with `JSONDisk`. Only use a folder that
  nobody but your application can write to.
- A weak but valid configuration. The package uses the cache as you configure it; choosing the settings is your
  responsibility.
