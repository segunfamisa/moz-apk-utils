# MOZ APK Utils

Utility and helper scripts for working with Firefox Android APK builds.

## Current capabilities

* Get the revision url that the build was created from.
  * Applies only to Nightly & Release builds. Does not work for debug builds

## Usage
```
# returns the revision url the APK was built from
uv run main.py get-revision file.apk

```