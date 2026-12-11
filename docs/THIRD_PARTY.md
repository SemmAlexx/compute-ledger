# Dependency and source notices

The original Compute Ledger Python, React/TypeScript, CSS, SQL recipe, tests, synthetic fixtures, screenshots and documentation are licensed under the repository MIT license. No private project source or client data was reused. Existing original portfolio tooling supplied configuration patterns only.

Dependencies are fetched during installation and are not vendored. Their licenses remain separate from this repository's MIT grant. The package versions and declared licenses inspected locally are recorded in `python-dependencies.json` and `frontend-dependencies.json`; the latter includes optional platform packages in the npm lockfile.

- FastAPI, Uvicorn, Pydantic, HTTPX, React, Vite, TypeScript and their dependencies retain the license declarations in those inventories (MIT, Apache-2.0, BSD and other listed permissive licenses).
- The Python test client's HTTPX transport includes **certifi, MPL-2.0**. It is an unmodified installed package, not a file distributed or relicensed by this source repository. Its notices and source obligations remain with that package if redistributed.
- The npm lock also contains **Lightning CSS packages, MPL-2.0**. They are installed unmodified by the build tool, not vendored or relicensed here. Retain their upstream notices when redistributing them.
- The local Python installer, pip 26.3.1, is included in the environment inventory as setup tooling, not an application dependency in `requirements.in`.
- Installed distributions retain their upstream `dist-info` / `LICENSE` notices. A downstream distributor bundling dependencies or compiled assets must retain the relevant notices, including bundled notices emitted by the build tool.

No Snowflake libraries, proprietary implementation source, commercial standards documents, logos, UI screenshots or sample account data are redistributed. The independently written SQL recipe and field meanings were reviewed against the linked official documentation; the recipe has not been executed on a Snowflake account. Snowflake names are descriptive trademarks and do not imply endorsement.

All example records and application screenshots were created for this repository. No generated client testimonials, real customer identities, achieved savings, certification claims or invented work history are used.

The generated visual in `docs/design/selected-concept.png` is a labelled design reference. Paired comparisons include that reference beside actual browser captures. Public product screens are actual synthetic application captures. System font stacks are referenced without bundling font files. The 1.2 redesign adds no dependency or third-party binary.

## Current 1.2 presentation

Current product screenshots are actual captures of original synthetic local workflows. Generated images under docs/design are labelled visual targets and are not product screenshots or browser evidence. System fonts are not redistributed. Locked dependency versions remain unchanged relative to the previous main release. Original dependency licenses and notices remain applicable.
