# Knowledge package format / 知识包格式

This page documents the current schema 1 implementation, not a new specification. The browser encoder and decoder are in [89-portable89.js](../web/packages/knowledge/89-portable89.js). The version service performs an additional archive-integrity check in [server.py](../server/server.py).

A `.kspkg` is a ZIP archive containing editable project data and resources.

| Entry | Purpose |
| --- | --- |
| portable-manifest.json | Format, schema, origin, scope, omitted fields, external references and file checksums |
| package.json | Editable knowledge-package data, including boards and resource references |
| resources/index.json | Resource metadata and associated binary paths |
| resources/<id>.bin | Binary resource content |

The browser requires manifest format `knowledge-studio-package`, schema `1` and scope `core-editable`. Each listed file has a path, size in bytes and lowercase SHA-256 digest. Duplicate paths, unlisted entries, invalid resource IDs and integrity mismatches are rejected by the browser decoder. The encoder limits content to 128 MiB; the decoder checks its own file, entry and content limits. Server-side archive validation is not a substitute for the full browser schema validation.

External references and omitted package-level features are recorded rather than silently assumed to be portable. The format does not establish authenticity or grant permission to execute embedded code. A matching digest verifies integrity against the manifest, not trust.

## Example

Download [sample.kspkg](../web/examples/sample.kspkg) and import it using the application's portable package interface with test data. The browser regression test decodes the sample, re-encodes it, checks the restored package identity, title and counts, and rejects an invalid file. It does not cover every possible package, nor verify every user interface action.

The existing migration utility is [web/migrations/convert.py](../web/migrations/convert.py). It requires a built web app, Playwright and Chromium; specify `--chromium` if the browser executable differs from the default.

## Compatibility

Schema changes should be explicit, preserve existing samples, and include migration and validation tests. Do not overwrite original user files during migrations.
