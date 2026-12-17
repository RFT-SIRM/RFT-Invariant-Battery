# Zenodo release checklist — first public version v1.0.0

This project uses a custom proprietary license. The repository does not use an SPDX license identifier. Do not allow Zenodo's default CC-BY 4.0 license to be applied to the archived files.

## Before creating the GitHub Release

1. Sign in to Zenodo through the GitHub account that controls `RFT-SIRM/RFT-Invariant-Battery`. Do not share passwords, recovery codes or access tokens.
2. In Zenodo's GitHub integration settings, authorize the integration and enable this public repository **before** creating the GitHub Release. Zenodo archives new GitHub releases; it does not create a DOI merely because `.zenodo.json` exists.
3. Confirm that the proposed GitHub tag, release title, `CITATION.cff` version, `.zenodo.json` version and `results/MANIFEST.json` version all say `v1.0.0` / `1.0.0` consistently.

## Required custom license check

The repository license is `RFT-Invariant-Battery — Business 1.0 Proprietary License`, in `LICENSE.md`. It is a custom license, not an SPDX license identifier. The `.zenodo.json` file intentionally does not set a standard `license` identifier, and Zenodo's GitHub integration may otherwise select its default license.

When the Zenodo record is created:

1. Open the record's metadata editor.
2. Edit the License field and choose **Add custom**.
3. Enter:
   - Title: `RFT-Invariant-Battery — Business 1.0 Proprietary License`
   - URL: `https://github.com/RFT-SIRM/RFT-Invariant-Battery/blob/v1.0.0/LICENSE.md`
   - Description: `All rights reserved. No commercial reuse without a separate written agreement with the rights holder. No patent license is granted by this repository license.`
4. Verify that the record no longer displays `CC-BY 4.0` or any other permissive default license for the files. Save and republish the metadata as Zenodo requires.

Zenodo allows record metadata to be edited after publication, but the license must be checked before treating the archive as complete. See the official [Zenodo GitHub/GitLab license instructions](https://support.zenodo.org/help/en-gb/24-github-integration/149-how-to-specify-a-license-for-a-software-record-on-github) and [custom-license deposit instructions](https://help.zenodo.org/docs/deposit/describe-records/licenses/).

## Metadata to verify

- Title: `RFT-Invariant-Battery: Vehicle-Energy Closure and Sierpiński Graph Diagnostics`
- Version: `1.0.0`
- Creator: `Evgeny Zaprudnov`
- ORCID: `0009-0007-8052-390X`
- Upload type: `software`
- GitHub tag: `v1.0.0`

A DOI is not to be invented or reserved in repository metadata. Record the actual version DOI only after Zenodo has issued it.
