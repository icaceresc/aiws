---
artifact_id: plan_aiws_visual_identity
artifact_version: 6
artifact_type: plan
owner: orchestrator_prime
status: completed
---

# AIWS visual identity

## Objective

Give AIWS a Human-approved canonical visual identity, roll it out to the repository and the OpenAI Plugin, and preserve the visual evolution that led to it as non-authoritative history. This mission changes visual identity only; it does not change AIWS architecture, semantics or methodology.

Owners: `assets/` holds the current identity (`banner.png` canonical banner; `logo.png` canonical AIWS medallion/logo; `social-preview.png` GitHub social preview derived from the banner). `legacy/visual-history/` holds the non-authoritative visual history. These aesthetics belong to visual identity/assets, never to Orchestrator Skill behavior.

## Human-approved visual semantics

- **A.I.W.S.** = the whole system.
- **ORCHESTRATOR** = the giant central, Master-Mold-inspired entity.
- **WORKERS** = the smaller, Sentinel-inspired agents.

Visual language: pixel art; retro sci-fi / mecha; magenta, violet, fuchsia, electric blue; integrated role typography (A.I.W.S. as system identity, ORCHESTRATOR and WORKER as role identifiers); cute but imposing; strong central character hierarchy.

## Phases

1. **Visual-history curation + canonical banner** - complete on `feat/aiws-visual-identity`. The Human-approved banner (corrected ORCHESTRATOR typography and hand refinement after a first candidate was blocked) is versioned byte-for-byte at `assets/banner.png` and displayed at the top of the root `README.md`. `legacy/visual-history/` preserves the Orchestrator Prime logo and four AIWS-generated iterations, and references the Master Mold homage instead of duplicating it. No third-party reference artwork entered the repository. `assets/logo.png` was left unchanged in this phase.
2. **AIWS medallion/logo** - complete on `feat/aiws-visual-identity`. The Human-approved AIWS medallion (1254x1254 PNG with transparent background; the banner's A.I.W.S. lettering in a restrained pixel-medallion form) is versioned byte-for-byte as the canonical logo at `assets/logo.png`. The former Orchestrator Prime logo remains preserved as Legacy at `legacy/visual-history/assets/orchestrator-prime-logo.png`. The builders, Plugin manifest and `dist/` are unchanged; Plugin remains 0.5.0.
3. **Repository + OpenAI Plugin visual rollout** - complete.
   - **Logo:** `assets/logo.png` kept as the approved design with a technical alpha cleanup only: the inner disc's unintended 250-254 alpha became fully opaque, stray alpha 1-2 pixels outside the medallion became fully transparent, RGB unchanged elsewhere, re-encoded (1399266 -> 1177162 bytes; largest composited difference 5/255 on white). Now 1254x1254 RGBA, SHA-256 `5439abb7186d28fcb0a8ecd1651b3c094c7301d337327a67b1b605cbe34796a8`. A.I.W.S. stays readable at 256, 64 and 32 px on white, gray and dark backgrounds, with no halo or fringe.
   - **Composer icon:** reuses `assets/logo.png`. The medallion already fills about 94% of its canvas and reads at 32-64 px; a derived icon would only help below about 24 px through a material simplification that needs Human approval.
   - **Light/dark:** one transparent asset for both themes; the navy outer outline separates it on light UI and the bright cyan ring on dark UI. No `logoDark` or `composerIconDark`.
   - **Brand colors:** `brandColor` `#0338E0`, the medallion ring's electric blue (median-cut centroid covering 7.65% of opaque logo pixels; the banner's dominant `#1E44B6` belongs to the same family); 7.94:1 against white. `brandColorDark` `#0B80F8`, the ring's mid electric blue (logo ring centroid, 5.48%); 4.18:1 against `#212121`. Both exceed the official OpenAI Plugin requirement of >= 2:1 (brandColor against white, brandColorDark against `#212121`). Correction: the Phase 3 claim that `brandColorDark` is unsupported came from the Codex manifest parser; the official OpenAI Plugin documentation supports `brandColor`, `brandColorDark`, `composerIcon`, `composerIconDark`, `logo` and `logoDark`.
   - **Social preview:** `assets/social-preview.png`, 1280x640 RGB, area-averaged (box) from the banner because the generated banner has no integer pixel grid and nearest-neighbour broke outlines and lettering; channels rounded to 6 bits (PSNR 46.6 dB, max error 2/255) to fit 990260 bytes. SHA-256 `323b1a1e76e99ac8aec213922fb0355f92e97a74f9960443a8e737b0029ee607`. To be uploaded manually in GitHub repository settings.
   - **Plugin 0.5.1** (visual identity patch; no Skill, capability or architecture change). Final OpenAI interface: `displayName`, `shortDescription`, `developerName`, `composerIcon` and `logo` (both `./assets/logo.png`), `brandColor` `#0338E0`, `brandColorDark` `#0B80F8`; no separate dark icon assets. `tools/build_openai_plugin.py` adds both brand colors and validates them as `#RRGGBB`; its allowlist is unchanged (one packaged visual asset, `assets/logo.png`). Portable package: 18 files, 0.5.1, ZIP SHA-256 `3ef7ba3e25326c3b0e2bea80d982efb6828b9969517a3c19dd8b2353cc9e3dfc`. OpenAI package: 19 files, 0.5.1, ZIP SHA-256 `312d534c2390ce193cb476b9ff927360d45d4f7cf59bf8744c90fa6babea8467`, packaged logo byte-identical to source. Both builds were reproduced with identical hashes.
4. **Independent verification + closure** - complete.
   - **First independent verification:** passed visual, manifest, package-content, security and scope checks, but failed cross-platform reproducibility: unchanged builders produced deterministic ZIPs on Windows whose bytes differed from the POSIX-built reference hashes.
   - **Cause:** both builders ordered ZIP members with native `Path` sorting, which orders `SKILL.md` against `references/` differently on Windows than on POSIX, and `tools/build_agent_plugin.py` left `ZipInfo.create_system` at the platform default.
   - **Remediation:** both builders now sort ZIP members by their package-relative POSIX path string, and the portable builder sets `create_system = 3` like the OpenAI builder. Package content, inventories, manifests and version 0.5.1 are unchanged.
   - **Cross-platform evidence:** two consecutive builds each on Windows Python 3.9.13 (zlib 1.2.12), Windows Python 3.13.9 (zlib 1.3.1) and WSL Linux Python 3.13.5 (zlib 1.3.1) all produced portable `3ef7ba3e25326c3b0e2bea80d982efb6828b9969517a3c19dd8b2353cc9e3dfc` (18 files) and OpenAI `312d534c2390ce193cb476b9ff927360d45d4f7cf59bf8744c90fa6babea8467` (19 files). Before the fix, Windows Python 3.9.13 produced portable `4f1e1788…` and OpenAI `bee8553a…`.
   - **Independent verification:** the rerun after the remediation passed, including cross-platform ZIP reproducibility.
   - **Live deployment:** Plugin 0.5.1 was deployed live in ChatGPT.
   - **Human visual gate:** PASSED. Observed live: the Plugin reports version 0.5.1; the AIWS medallion appears correctly in Plugin settings; the composer icon appears correctly beside `@AI Work System` and stays readable at actual small UI size; dark-mode appearance is approved; all four Skills remain present. The Human approved the visual identity as final.
   - **Social preview:** `assets/social-preview.png` is prepared and validated; the GitHub upload is deferred because it is unavailable for the current private repository, and the asset stays tracked for future use. Not a blocker.
   - **Integration:** fast-forward merge of `feat/aiws-visual-identity` into `main`.

## Next task

None. The mission is completed.

## Gates

- Each phase is authorized separately; the Human approves every canonical visual asset.
- The OpenAI builder consumes `assets/logo.png` directly; the live ChatGPT Plugin is 0.5.1.
- Merge to `main` requires its own authorization.

## Out of scope

- Any change to AIWS architecture, Skills, Worker Core or methodology.
- Storing third-party reference material (reference sheets, typefaces, image-search captures) in the repository.

## DONE

All criteria are satisfied.

- The canonical banner is tracked and displayed in the root README.
- Meaningful visual history is preserved as non-authoritative Legacy without third-party reference material.
- An approved AIWS medallion/logo replaces `assets/logo.png` and is rolled out to the Plugin.
- Independent verification passes and the work is integrated through the applicable gate.
