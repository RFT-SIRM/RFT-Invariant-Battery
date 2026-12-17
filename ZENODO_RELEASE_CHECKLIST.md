# Zenodo release checklist — first public version v1.0.0

The repository uses a custom proprietary license: `RFT-Invariant-Battery — Business 1.0 Proprietary License`. It is not an SPDX identifier. The Zenodo record must be created as a **manual deposit** so that the custom license can be selected before publication.

## Important: do not use automatic GitHub-to-Zenodo archiving for this license

Zenodo's current GitHub/GitLab integration reads `.zenodo.json` first. When that file is present, `CITATION.cff` is ignored for release archiving. Zenodo uses SPDX license identifiers in these metadata files. If the license is not recognized, Zenodo can fall back to its default CC-BY 4.0 license. Therefore, do **not** enable the automatic GitHub integration for this repository's first archive while the custom proprietary license is in force.

Official documentation:
- [How Zenodo determines software licenses for GitHub/GitLab releases](https://support.zenodo.org/help/en-gb/24-github-integration/149-how-to-specify-a-license-for-a-software-record-on-github)
- [Zenodo: add a custom license during a deposit](https://help.zenodo.org/docs/deposit/describe-records/licenses/)
- [Zenodo: create a manual upload](https://help.zenodo.org/docs/deposit/create-new-upload/)

## Manual deposit procedure

1. Sign in to Zenodo. Do not share passwords, recovery codes or access tokens.
2. Choose **New upload**. Upload the source archive for GitHub release `v1.0.0` (the repository's source ZIP is suitable). Do not publish the record yet.
3. Set resource type to `Software`.
4. Enter the title, creator, ORCID, description and version shown below.
5. In the License field, replace the default CC-BY 4.0 by choosing **Add custom**.
6. Enter the custom license details below, save the draft, then inspect the draft metadata and file visibility before publishing.
7. Publish only after verifying that the record displays the custom proprietary license and not CC-BY 4.0 or another permissive default.

## Custom license details

- Title: `RFT-Invariant-Battery — Business 1.0 Proprietary License`
- URL: `https://github.com/RFT-SIRM/RFT-Invariant-Battery/blob/v1.0.0/LICENSE.md`
- Description: `All rights reserved. No commercial reuse without a separate written agreement with the rights holder. No patent license is granted by this repository license.`

## Metadata to verify

- Title: `RFT-Invariant-Battery: Vehicle-Energy Closure and Sierpiński Graph Diagnostics`
- Version: `1.0.0`
- Creator: `Evgeny Zaprudnov`
- ORCID: `0009-0007-8052-390X`
- Affiliation: `RFT-SIRM`
- Resource type: `Software`
- GitHub release: `v1.0.0`

A DOI is registered by Zenodo when the record is published. Do not invent or pre-fill a DOI in repository metadata. Add the actual DOI to the repository only after Zenodo issues it.
