# Local processing boundaries

The provided server binds to `127.0.0.1`. It has no user authentication, shared workspaces, TLS termination or remote deployment configuration. Do not expose it through a public tunnel, proxy or network interface. Same-origin write checks, host validation and JSON content-type enforcement reduce browser-origin attacks; they do not replace authentication.

The app accepts only the documented CSV column sets. It never executes uploaded values as SQL, templates, JavaScript or shell commands. It does not accept a database connection string, credentials or an arbitrary download URL. Report labels and metadata are escaped in HTML, and formula-like warehouse CSV cells are prefixed for spreadsheet safety. Export pages contain no executable scripts.

CSV files are limited to 1.5 MB / 10,000 records each; import requests to 6 MB; saved report count to 100. A SHA-256 fingerprint covers the UTF-8 CSV bytes as received, preserving BOM and line endings. It establishes reproducibility against the supplied export, not its authenticity or completeness.

The default `.creditlens/` directory is created with mode 0700 and the SQLite file with 0600. Raw CSV bytes are not stored by the app. Normalized reports still contain potentially confidential warehouse names, query IDs, tags and credit amounts. They are not encrypted. Use only data you are authorized to process and inspect exported reports before sharing.

Deleting a report removes its database record with SQLite secure-delete enabled. This does not promise forensic deletion from filesystem snapshots, backups, browser downloads or exported files. No real client metadata or credentials are included in this repository.

Dependency scans are point-in-time checks and do not constitute a security assessment or compliance certification. Report suspected issues privately through the repository owner's GitHub contact route without posting sensitive data publicly.
