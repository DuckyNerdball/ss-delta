# Contributing to ss-delta

## Report a problem or suggest a change

Start with the [installation guide](../docs/INSTALLING.md) and search the
[existing issues](https://github.com/vita-recomps/ss-delta/issues). If an issue
already covers the problem, add your version, device and any new evidence there.
Otherwise, use the [issue chooser](https://github.com/vita-recomps/ss-delta/issues/new/choose).
See the [security policy](SECURITY.md) for private vulnerability reports.

## Make a change

* See [Building ss-delta](../docs/BUILDING.md) for the source build and test setup.
  For a large change, open an issue first so the approach can be discussed.
* Use the repositories linked by the [submodule configuration](../.gitmodules)
  for shared Vita3K or recompiler changes. If ss-delta also needs a change or
  a submodule update, link the related pull requests.
* Test with your own supported 1.30 dump in a separate install with a copy
  of your save. For gameplay changes, compare against Vita3K when relevant.
* Open a pull request against `main`. Say how you tested it, including the
  platform, device and game edition when they matter. List any relevant paths
  or platforms you could not verify.

Keep game dumps, firmware, licences, extracted assets, generated game code
and private data out of commits and attachments. For bug reports, share a
redacted log as described in [Reporting a problem](../docs/INSTALLING.md#reporting-a-problem).
Follow the [code of conduct](CODE_OF_CONDUCT.md) in issues and pull requests.
